"""Gruppe 1: Frostschloss (Mauern, Türme, Tor, Treppe, Ausstattung)."""
from common import *
from asset import *
from reg import asset
G = 'Frostschloss'


@asset
def turm():
    a = Asset('RF_Turm', 'Spitzturm', G, 'Schlanker Turm mit blauem Spitzdach und Goldspitze, 17 m', dur=8)
    t = tower(1.5, 9.0, 6.5, 8, True, 3, seed=2)
    t = t + tower(0.55, 2.2, 2.4, 6, False, 1, seed=4, gold_band=False).t(1.35, 6.4, 0.5)
    t = t + lathe([(0.2, 0), (0.62, 0.9)], 6, P['stein2']).r(180, 0, 0).t(1.35, 6.4, 0.5)  # Erker-Konsole
    snow_on(t, 0.6)
    a.add(t)
    # Wimpel an der Spitze
    flag = extrude([(0, 0), (1.0, 0.18), (0, 0.36)], 0.03, P['stoff2']).t(0.06, 0, 0)
    a.wave(flag.t(0, 16.2, 0), lambda V: np.stack([0 * V[:, 0], 0 * V[:, 0], 0.12 * V[:, 0] * np.sin(V[:, 0] * 6)], 1),
           lambda V: np.stack([0 * V[:, 0], 0 * V[:, 0], 0.12 * V[:, 0] * np.cos(V[:, 0] * 6)], 1), cyc=6, kind='fahne')
    return a


@asset
def mauer():
    a = Asset('RF_Mauer', 'Ringmauer', G, 'Mauerstück 7,6 m mit Zinnen, Wehrgang und Eiszapfen')
    L, H, D = 7.6, 5.6, 1.3
    w = box(L, H, D, P['stein']).vary(0.05, 3)
    # Quaderfugen als leicht versetzte Bänder
    for i, y in enumerate(np.arange(0.9, H, 0.9)):
        w = w + box(L + 0.02, 0.07, D + 0.04, P['stein2']).t(0, y, 0)
    plinth = box(L + 0.1, 0.7, D + 0.35, P['stein3']).vary(0.06, 4)
    top = box(L + 0.05, 0.25, D + 0.3, P['weiss']).t(0, H, 0)
    cren = M()
    for i in range(7):
        x = -L / 2 + 0.55 + i * (L - 1.1) / 6
        cren = cren + box(0.62, 0.7, 0.42, P['weiss']).t(x, H + 0.25, D / 2 - 0.05).vary(0.04, i)
        cren = cren + box(0.62, 0.45, 0.3, P['weiss']).t(x, H + 0.25, -D / 2 + 0.05)
    # Pilaster
    pil = M()
    for x in (-L / 2 + 0.2, 0, L / 2 - 0.2):
        pil = pil + box(0.55, H - 0.2, 0.22, P['stein2']).t(x, 0.2, D / 2 + 0.08)
    ic = icicles(np.linspace(-L / 2 + 0.3, L / 2 - 0.3, 14), H - 0.02, 0.25 + 0.5 * np.abs(np.sin(np.arange(14) * 1.7)), 0.07, 5).t(0, 0, D / 2 + 0.12)
    m = w + plinth + top + cren + pil
    snow_on(m, 0.6)
    a.add(m, ic)
    return a


@asset
def mauerturm():
    a = Asset('RF_Mauerturm', 'Mauerturm', G, 'Runder Wehrturm für die Ringmauer, 12 m')
    t = tower(2.1, 7.2, 4.6, 10, True, 2, seed=7)
    t = t + lathe([(2.5, 0), (2.25, 1.0)], 10, P['stein3']).vary(0.05)
    snow_on(t, 0.6)
    ic = M()
    for i in range(10):
        a_ = i / 10 * 360 + 18
        ic = ic + icicles([0], 7.68, [0.3 + 0.35 * ((i * 7) % 3)], 0.07, 5).t(0, 0, 2.5).r(0, a_, 0)
    a.add(t, ic)
    return a


@asset
def tor():
    a = Asset('RF_Tor', 'Schlosstor', G, 'Torbau mit Spitzbogen (3,6 × 5 m Durchgang), Runen-Schlussstein und Türmchen', dur=8)
    W, H, D = 10.0, 8.0, 2.2
    ow, oh = 3.6, 5.0
    # Mauer mit Durchgang: links, rechts, Sturz
    side = (W - ow) / 2
    m = box(side, H, D, P['stein']).t(-(ow / 2 + side / 2), 0, 0).vary(0.05, 1)
    m = m + box(side, H, D, P['stein']).t(ow / 2 + side / 2, 0, 0).vary(0.05, 2)
    m = m + box(ow, H - oh - 0.9, D, P['stein']).t(0, oh + 0.9, 0)
    # Bogenfüllung über dem Durchgang (Spitzbogenumriss oben)
    poly = pointed_arch(ow, oh + 0.9, 0.62, 6)
    tymp = extrude([(ow / 2, oh + 0.95), (ow / 2, 0.0 + oh * 0.62)] + [(x, y) for x, y in poly if y > oh * 0.62][::-1][1:-1] + [(-ow / 2, oh * 0.62), (-ow / 2, oh + 0.95)], D * 0.98, P['stein'])
    m = m + tymp
    frame = arch_frame(ow + 0.5, oh + 0.95, 0.45, D + 0.25, P['weiss'], 'solid', 8).t(0, 0, 0)
    m = m + frame
    # Giebel mit Rosettenfenster
    gable = extrude([(-W / 2 + 0.6, 0), (W / 2 - 0.6, 0), (0, 3.2)], 0.9, P['stein2']).t(0, H, D / 2 - 0.45)
    m = m + gable + box(W + 0.3, 0.35, D + 0.3, P['weiss']).t(0, H - 0.05, 0)
    m = m + torus(0.85, 0.11, 12, 4, P['gold'], 'gold').r(90, 0, 0).t(0, H + 1.15, D / 2 + 0.05)
    m = m + disc(0.78, 12, P['glas'], 'rune').r(90, 0, 0).t(0, H + 1.15, D / 2 + 0.02)
    for k in range(6):
        m = m + box(0.06, 1.5, 0.05, P['gold'], 'gold', center_y=True).r(0, 0, k * 30).t(0, H + 1.15, D / 2 + 0.08)
    # Flankentürmchen
    for sx in (-1, 1):
        m = m + tower(1.0, H + 1.2, 4.2, 8, True, 2, seed=3 + sx, gold_band=True).t(sx * (W / 2 + 0.3), 0, 0.2)
    # Fenster
    for sx in (-1, 1):
        m = m + window(0.7, 1.5, 0.14).t(sx * (ow / 2 + 1.3), H * 0.62, D / 2 + 0.02)
    snow_on(m, 0.62)
    ic = icicles(np.linspace(-ow / 2 - 0.2, ow / 2 + 0.2, 9), oh * 0.62 + 0.1, [0.2, 0.35, 0.5, 0.4, 0.3, 0.45, 0.55, 0.3, 0.2], 0.06, 5).t(0, 0, D / 2 + 0.2)
    a.add(m, ic)
    # Schlussstein mit Rune: pulsiert
    key = crystal(0.32, 0.9, 6, 0.4, 0.4, P['rune'], 'rune').r(180, 0, 0).t(0, oh + 1.25, D / 2 + 0.3)
    keyfr = lathe([(0.45, 0), (0.45, 0.2)], 6, P['gold'], 'gold').r(90, 0, 0).t(0, oh + 0.85, D / 2 + 0.12)
    a.add(keyfr)
    a.part(key, (0, oh + 0.85, D / 2 + 0.3), pulse(0.1, 4), 'pulsieren')
    return a


@asset
def treppe():
    a = Asset('RF_Treppe', 'Prunktreppe', G, 'Treppenlauf 8,4 m breit, 10 Stufen auf 2,5 m Höhe, Ursprung an der untersten Stufe')
    W, n, h, d = 8.4, 10, 0.25, 0.55
    m = M()
    for i in range(n):
        st = box(W, h * (i + 1), d, P['stein'] if i % 2 else P['stein2']).t(0, 0, -i * d - d / 2).vary(0.03, i)
        nose = box(W + 0.02, 0.06, 0.08, P['weiss']).t(0, h * (i + 1) - 0.06, -i * d)
        m = m + st + nose
    for sx in (-1, 1):
        m = m + box(0.7, h * n + 0.2, n * d, P['stein3']).t(sx * (W / 2 + 0.35), 0, -n * d / 2).vary(0.04, 9)
    snow_on(m, 0.7, 0.6, 3)
    a.add(m)
    return a


@asset
def gelaender():
    a = Asset('RF_Gelaender', 'Balustrade', G, 'Geländerstück 2,4 m mit gedrechselten Docken und Schneehaube')
    L = 2.4
    m = box(L, 0.18, 0.42, P['weiss'])
    for i in range(6):
        x = -L / 2 + 0.2 + i * (L - 0.4) / 5
        m = m + lathe([(0.09, 0.18), (0.13, 0.3), (0.07, 0.48), (0.12, 0.68), (0.06, 0.85), (0.1, 0.95)], 6, P['weiss']).t(x, 0, 0)
    m = m + box(L + 0.06, 0.14, 0.4, P['stein']).t(0, 0.95, 0)
    m.vary(0.03, 2)
    cap = blob(0.5, 1, 0.22, 0.1, 4, P['schnee'], 'snow').s(L * 1.0, 1, 0.48).t(0, 1.09, 0)
    cap.V[:, 1] = np.maximum(cap.V[:, 1], 1.09)
    a.add(m, cap)
    return a


@asset
def gelaenderpfosten():
    a = Asset('RF_Pfosten', 'Treppenpfeiler', G, 'Endpfeiler der Balustrade mit Schneekissen und Eiszapfen')
    m = box(0.8, 0.25, 0.8, P['stein3']) + box(0.62, 1.15, 0.62, P['weiss']).t(0, 0.25, 0) + box(0.82, 0.18, 0.82, P['stein']).t(0, 1.4, 0)
    m = m + box(0.66, 0.08, 0.66, P['gold'], 'gold').t(0, 0.9, 0)
    m.vary(0.03, 5)
    cap = blob(0.45, 1, 0.45, 0.12, 6, P['schnee'], 'snow').s(1.05, 1, 1.05).t(0, 1.58, 0)
    cap.V[:, 1] = np.maximum(cap.V[:, 1], 1.58)
    ic = M()
    for k in range(4):
        ic = ic + icicles([-0.25, 0.05, 0.3], 1.4, [0.22, 0.35, 0.18], 0.04, 4).t(0, 0, 0.42).r(0, k * 90, 0)
    a.add(m, cap, ic)
    return a


@asset
def kandelaber():
    a = Asset('RF_Kandelaber', 'Goldkandelaber', G, 'Dreiarmige Goldlaterne für die Treppe, Flammen flackern', dur=6)
    g, g2 = P['gold'], P['gold2']
    m = lathe([(0.32, 0), (0.3, 0.12), (0.12, 0.25), (0.08, 0.6), (0.06, 2.3), (0.1, 2.4), (0.05, 2.5)], 8, g2, 'gold')
    m = m + lathe([(0.12, 1.0), (0.16, 1.1), (0.12, 1.2)], 8, g, 'gold')
    flames = []
    tips = [(0, 2.95, 0)]
    for k in range(4):
        ang = k * 90 + 45
        arm = tube([(0, 2.1, 0), (0.35, 2.15, 0), (0.62, 2.35, 0), (0.66, 2.55, 0)], 0.035, 5, g, 'gold', caps=False)
        arm = arm + cyl(0.07, 0.1, 6, col=g, mat='gold').t(0.66, 2.52, 0)
        m = m + arm.r(0, ang, 0)
        x, z = np.cos(np.radians(-ang)) * 0.66, np.sin(np.radians(-ang)) * 0.66
        tips.append((float(np.cos(np.radians(ang)) * 0.66 * 1), 2.62, float(-np.sin(np.radians(ang)) * 0.66)))
    m = m + cyl(0.09, 0.12, 6, col=g, mat='gold').t(0, 2.85, 0)
    # Laternengläser
    for i, (x, y, z) in enumerate(tips):
        glass = lathe([(0.0, 0), (0.12, 0.04), (0.13, 0.26), (0.06, 0.34), (0, 0.36)], 6, P['flamme'], 'warm').t(x, y, z)
        cage = M()
        for k in range(3): cage = cage + box(0.02, 0.32, 0.02, g, 'gold').t(0, 0, 0.13).r(0, k * 120, 0)
        m = m + cage.t(x, y + 0.02, z)
        a.part(glass, (x, y, z), flicker(0.14, (5, 9, 13), i * 1.3, (0.9, 1.0, 0.9)), 'flackern')
    a.add(m)
    return a


@asset
def bergfried():
    a = Asset('RF_Bergfried', 'Bergfried', G, 'Hauptburg aus sieben Türmen, Mittelturm 27 m, Grundfläche etwa 14 × 12 m', dur=10)
    m = M()
    # Sockelbau
    base = box(12, 7, 9, P['stein']).vary(0.05, 1) + box(12.4, 0.4, 9.4, P['weiss']).t(0, 7, 0)
    for i in range(10):
        base = base + box(0.6, 0.6, 0.4, P['weiss']).t(-5.4 + i * 1.2, 7.4, 4.5)
    base = base + box(13, 0.8, 10, P['stein3']).vary(0.05, 2)
    m = m + base
    # Haupt- und Nebentürme
    m = m + tower(2.2, 17, 8.5, 10, True, 4, seed=11).t(0, 0, -0.5)
    m = m + tower(1.1, 4.0, 3.0, 8, True, 1, seed=12).t(0, 17.6, -0.5).s(1, 1, 1)  # Laterne auf dem Hauptturm? (wird vom Dach verdeckt)
    for sx, sz, R, H, rf, sd in [(-5.2, 3.2, 1.3, 11, 5.5, 21), (5.2, 3.2, 1.3, 11, 5.5, 22), (-5.6, -3.4, 1.5, 13, 6.5, 23),
                                 (5.6, -3.4, 1.5, 13, 6.5, 24), (-2.8, 3.8, 0.9, 9.5, 4.2, 25), (2.8, 3.8, 0.9, 9.5, 4.2, 26)]:
        m = m + tower(R, H, rf, 8, True, 2, seed=sd).t(sx, 0, sz)
    # Giebel und Tor der Hauptburg
    m = m + extrude([(-3, 0), (3, 0), (0, 3.4)], 0.8, P['stein2']).t(0, 7.4, 4.2)
    m = m + window(1.4, 2.6, 0.2).t(0, 3.6, 4.52)
    m = m + arch_frame(2.6, 3.6, 0.35, 0.8, P['weiss'], 'solid', 7).t(0, 0, 4.6)
    m = m + extrude(pointed_arch(2.2, 3.3, 0.6, 5), 0.2, P['dunkel']).t(0, 0, 4.45)
    m = m + torus(1.1, 0.13, 14, 4, P['gold'], 'gold').r(90, 0, 0).t(0, 9.0, 4.65)
    m = m + disc(1.0, 14, P['glas'], 'rune').r(90, 0, 0).t(0, 9.0, 4.62)
    snow_on(m, 0.6)
    ic = icicles(np.linspace(-5.6, 5.6, 22), 7.0, 0.3 + 0.5 * np.abs(np.sin(np.arange(22) * 2.3)), 0.08, 5).t(0, 0, 4.72)
    a.add(m, ic)
    # Fahnen auf den vorderen Türmen
    for sx in (-1, 1):
        flag = extrude([(0, 0), (1.4, 0.25), (0, 0.5)], 0.03, P['stoff2']).t(0.07 if sx > 0 else 0.07, 0, 0)
        x0 = sx * 5.2
        a.wave(flag.t(x0, 11.5 + 0.5 + 5.5 * 1.1 + 0.2, 3.2), lambda V, x0=x0: np.stack([0 * V[:, 0], 0 * V[:, 0], 0.15 * (V[:, 0] - x0) * np.sin((V[:, 0] - x0) * 5)], 1),
               lambda V, x0=x0: np.stack([0 * V[:, 0], 0 * V[:, 0], 0.15 * (V[:, 0] - x0) * np.cos((V[:, 0] - x0) * 5)], 1), cyc=8, kind='fahne')
    return a


@asset
def tuermchen():
    a = Asset('RF_Tuermchen', 'Ecktürmchen', G, 'Kleiner Erkerturm für Mauerkronen, 4,6 m')
    t = tower(0.6, 2.2, 2.2, 6, False, 1, seed=31, gold_band=True)
    t = t + lathe([(0.15, -0.9), (0.66, 0)], 6, P['stein2']).vary(0.05)
    snow_on(t, 0.6)
    a.add(t.t(0, 0.9, 0))
    return a


@asset
def thron():
    a = Asset('RF_Thron', 'Eisthron', G, 'Thron des Frostkolosses aus Eis und Gold, 5,5 m hoch', dur=8)
    m = box(4.2, 0.5, 3.2, P['stein3']).vary(0.05) + box(3.4, 0.5, 2.6, P['stein2']).t(0, 0.5, 0)
    m = m + box(2.4, 0.9, 1.6, P['eis3'], 'ice').t(0, 1.0, 0.2).vary(0.08, 3)
    m = m + box(2.6, 0.18, 1.8, P['gold'], 'gold').t(0, 1.9, 0.2)
    back = extrude([(-1.3, 0), (1.3, 0), (1.3, 2.4), (0.8, 3.2), (0, 4.1), (-0.8, 3.2), (-1.3, 2.4)], 0.5, P['eis'], 'ice').t(0, 1.9, -0.6)
    m = m + back.jitter(0.05, 4)
    for sx in (-1, 1):
        m = m + box(0.4, 0.7, 1.7, P['eis2'], 'ice').t(sx * 1.25, 1.9, 0.2) + ico(0.22, 0, P['gold'], 'gold').t(sx * 1.25, 2.75, 0.95)
        for k, (h, dx) in enumerate([(2.6, 0.95), (2.0, 1.45), (1.5, 1.85)]):
            m = m + crystal(0.22, h, 6, 0.35, 0.1, P['eis2'], 'ice').r(0, 0, -sx * (10 + k * 12)).t(sx * dx, 3.0 + (2 - k) * 0.4, -0.65)
    m = m + crystal(0.3, 2.0, 6, 0.4, 0.1, P['eis2'], 'ice').t(0, 5.4, -0.65)
    snow_on(m, 0.75, 0.3)
    a.add(m)
    gem = crystal(0.28, 0.75, 6, 0.4, 0.4, P['rune'], 'rune').t(0, -0.37, 0)
    a.part(gem, (0, 4.75, -0.28), combo(spin((0, 1, 0), 1), bob(0.05, 2)), 'drehen')
    return a


@asset
def saeule():
    a = Asset('RF_Saeule', 'Hofsäule', G, 'Säule 5 m mit Frostkapitell, Deckung im Bosskampf (Durchmesser 1,2 m)')
    sh = lathe([(0.55, 0.6), (0.5, 0.8), (0.46, 4.0), (0.5, 4.2)], 10, P['stein']).vary(0.04, 2)
    for k in range(10):
        sh = sh + box(0.08, 3.2, 0.06, P['stein2']).t(0, 0.8, 0.47).r(0, k * 36, 0)
    base = lathe([(0.8, 0), (0.8, 0.3), (0.65, 0.42), (0.6, 0.6)], 10, P['weiss'])
    cap = lathe([(0.5, 4.2), (0.8, 4.6), (0.85, 4.75), (0.85, 5.0)], 10, P['weiss']) + lathe([(0.82, 4.55), (0.86, 4.62)], 10, P['gold'], 'gold')
    m = sh + base + cap
    snow_on(m, 0.7)
    ic = M()
    for k in range(8): ic = ic + icicles([0], 4.58, [0.25 + 0.2 * (k % 3)], 0.06, 5).t(0, 0, 0.8).r(0, k * 45 + 10, 0)
    a.add(m, ic, blob(0.7, 1, 0.3, 0.12, 3, P['schnee'], 'snow').t(0, 5.0, 0))
    return a


@asset
def saeulebruch():
    a = Asset('RF_SaeuleBruch', 'Gebrochene Säule', G, 'Umgestürzte Säule mit Trümmern, für Ruinen')
    sh = lathe([(0.55, 0.6), (0.5, 0.8), (0.47, 2.1), (0.4, 2.3), (0.2, 2.45)], 10, P['stein']).vary(0.05, 2).jitter(0.05, 3)
    base = lathe([(0.8, 0), (0.8, 0.3), (0.65, 0.42), (0.6, 0.6)], 10, P['weiss'])
    top = lathe([(0.3, 0), (0.47, 0.15), (0.47, 1.5), (0.5, 1.7), (0.8, 2.1), (0.85, 2.4)], 10, P['stein']).r(0, 0, 90).t(2.9, 0.55, 0.7).vary(0.05, 7).jitter(0.04, 8)
    m = sh + base + top
    for i in range(5):
        m = m + rock(0.25 + 0.06 * i, 0, 0.7, 0.3, i, P['stein2']).t(-0.9 + i * 0.5, 0, 1.2 - (i % 2) * 0.5)
    snow_on(m, 0.55)
    a.add(m)
    return a


@asset
def bogen():
    a = Asset('RF_Bogen', 'Spitzbogen', G, 'Freistehender Spitzbogen 4 m Durchgang, 6,5 m hoch')
    m = arch_frame(4.6, 6.0, 0.6, 1.0, P['stein'], 'solid', 10).vary(0.05, 2)
    for sx in (-1, 1):
        m = m + box(1.0, 0.6, 1.4, P['stein3']).t(sx * 2.45, 0, 0) + box(0.4, 0.4, 0.4, P['gold'], 'gold').t(sx * 2.45, 0.6, 0.5)
    m = m + crystal(0.25, 0.8, 6, 0.4, 0.3, P['rune'], 'rune').r(180, 0, 0).t(0, 6.5, 0.45)
    snow_on(m, 0.55)
    ic = icicles(np.linspace(-0.8, 0.8, 6), 5.6, [0.3, 0.5, 0.7, 0.6, 0.45, 0.3], 0.06, 5)
    a.add(m, ic)
    return a


@asset
def banner():
    a = Asset('RF_Banner', 'Frostbanner', G, 'Wandbanner 1,4 × 3,6 m mit Schneeflockenwappen, weht im Wind', dur=6)
    pole = cyl(0.06, 1.8, 6, col=P['gold'], mat='gold').r(0, 0, 90).t(0.9, 4.0, 0) + ico(0.1, 0, P['gold'], 'gold').t(-0.95, 4.0, 0) + ico(0.1, 0, P['gold'], 'gold').t(0.95, 4.0, 0)
    a.add(pole)
    cloth = M()
    W, H = 1.4, 3.6
    pts = [(-W / 2, 0), (0, 0.45), (W / 2, 0), (W / 2, H), (-W / 2, H)]
    body = extrude(pts, 0.03, P['stoff'])
    # feiner unterteilen für die Welle
    body = plane(W, H, 4, 12, P['stoff']).r(90, 0, 0).t(0, H / 2, 0)
    body.V[:, 1] = np.where(body.V[:, 1] < 0.6, body.V[:, 1] + (0.45 - np.abs(body.V[:, 0]) * 0.45 / (W / 2)) * (1 - body.V[:, 1] / 0.6), body.V[:, 1])
    back = body.copy().s(1, 1, -1).t(0, 0, -0.005)
    trim = plane(W, 0.16, 4, 1, P['gold']).r(90, 0, 0).t(0, H - 0.25, 0.01)
    flake = M()
    for k in range(6):
        flake = flake + box(0.08, 0.7, 0.02, P['weiss'], center_y=True).r(0, 0, k * 60) + box(0.05, 0.25, 0.02, P['weiss'], center_y=True).r(0, 0, k * 60 + 30).t(0, 0, 0).fn(lambda V, k=k: V + [np.sin(np.radians(k * 60)) * -0.22, np.cos(np.radians(k * 60)) * 0.22, 0])
    flake = flake.t(0, H * 0.55, 0.02)
    cl = body + back + trim + flake
    cl.t(0, 4.0 - H, 0)
    amp = lambda V: 0.13 * np.clip((4.0 - V[:, 1]) / H, 0, 1)
    a.wave(cl, lambda V: np.stack([0 * V[:, 0], 0 * V[:, 0], amp(V) * np.sin(V[:, 1] * 2.2 + V[:, 0] * 1.5)], 1),
           lambda V: np.stack([0 * V[:, 0], 0 * V[:, 0], amp(V) * np.cos(V[:, 1] * 2.2 + V[:, 0] * 1.5)], 1), cyc=3, kind='fahne')
    return a


@asset
def rosette():
    a = Asset('RF_Rosette', 'Rosettenfenster', G, 'Rundes Buntglasfenster aus Eis, Durchmesser 2,6 m, leuchtet', dur=8)
    fr = torus(1.25, 0.16, 16, 5, P['weiss']).r(90, 0, 0) + torus(0.45, 0.08, 10, 4, P['gold'], 'gold').r(90, 0, 0)
    for k in range(8):
        fr = fr + box(0.07, 0.8, 0.1, P['gold'], 'gold').t(0, 0.42, 0).r(0, 0, k * 45)
    m = fr
    glass = M()
    for k in range(8):
        petal = extrude([(0, 0.45), (0.36, 0.75), (0.3, 1.1), (0, 1.18), (-0.3, 1.1), (-0.36, 0.75)], 0.05, P['glas'] if k % 2 else P['violett'], 'rune' if k % 2 else 'aurora')
        glass = glass + petal.r(0, 0, k * 45 + 22.5)
    center = disc(0.42, 8, P['runeh'], 'rune').r(90, 0, 0)
    a.add(m.t(0, 1.4, 0), glass.t(0, 1.4, 0))
    a.part(center.t(0, 1.4, 0.03), (0, 1.4, 0), spin((0, 0, 1), 1), 'drehen')
    return a


@asset
def wappen():
    a = Asset('RF_Wappen', 'Wappenschild', G, 'Wappen des Frostreichs mit gekreuzten Speeren, 2,2 m')
    sh = extrude([(-0.6, 0.35), (0.6, 0.35), (0.62, 0.9), (0.6, 1.4), (0, 1.55), (-0.6, 1.4), (-0.62, 0.9)], 0.12, P['stoff']) 
    sh = sh + extrude([(0, -0.1), (0.62, 0.35), (-0.62, 0.35)], 0.12, P['stoff']).t(0, 0, 0)
    rim = M()
    poly = [(-0.66, 1.44), (0, 1.62), (0.66, 1.44), (0.66, 0.35), (0, -0.18), (-0.66, 0.35)]
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        L = np.hypot(x1 - x0, y1 - y0)
        rim = rim + box(L, 0.08, 0.16, P['gold'], 'gold', center_y=True).r(0, 0, np.degrees(np.arctan2(y1 - y0, x1 - x0))).t((x0 + x1) / 2, (y0 + y1) / 2, 0)
    cr = crystal(0.18, 0.7, 6, 0.4, 0.4, P['rune'], 'rune').r(90, 0, 0).t(0, 0.75, 0.0).s(1, 1, 0.5).t(0, 0, 0.08)
    spears = M()
    for sx in (-1, 1):
        sp = cyl(0.035, 2.2, 5, col=P['holz']).t(0, -1.1, 0) + cone(0.08, 0.35, 4, P['metall']).t(0, 1.1, 0)
        spears = spears + sp.r(0, 0, sx * 38).t(0, 0.7, -0.1)
    a.add((sh + rim + cr + spears).t(0, 0.4, 0))
    return a


@asset
def statue():
    a = Asset('RF_Statue', 'Wächterstatue', G, 'Eisritter mit Schwert auf Sockel, 4,2 m')
    ped = box(1.6, 0.3, 1.6, P['stein3']) + box(1.3, 1.0, 1.3, P['stein']).t(0, 0.3, 0) + box(1.6, 0.25, 1.6, P['weiss']).t(0, 1.3, 0)
    ped.vary(0.04, 2)
    c, c2 = P['eis'], P['eis2']
    body = M()
    body = body + lathe([(0.32, 0), (0.42, 0.5), (0.5, 1.05), (0.34, 1.25)], 8, c, 'ice')  # Rock/Torso
    body = body + box(1.1, 0.28, 0.5, c2, 'ice').t(0, 1.05, 0)  # Schultern
    body = body + lathe([(0.0, 0), (0.2, 0.05), (0.22, 0.3), (0.16, 0.42), (0, 0.48)], 7, c2, 'ice').t(0, 1.3, 0)  # Helm
    body = body + box(0.32, 0.06, 0.04, P['eistief'], 'ice').t(0, 1.48, 0.2)
    for sx in (-1, 1):
        body = body + crystal(0.07, 0.5, 4, 0.5, 0.1, c2, 'ice').r(0, 0, sx * 35).t(sx * 0.15, 1.65, -0.02)  # Helmzacken
        body = body + tube([(sx * 0.48, 1.2, 0), (sx * 0.4, 0.85, 0.25), (sx * 0.1, 0.7, 0.38)], 0.1, 5, c, 'ice')
    sword = box(0.12, 1.7, 0.05, P['eis2'], 'ice').t(0, -1.55, 0) + box(0.5, 0.08, 0.1, P['gold'], 'gold').t(0, 0.15, 0) + cyl(0.04, 0.35, 5, col=P['gold'], mat='gold').t(0, 0.2, 0)
    body = body + sword.t(0, 0.7, 0.45)
    body.jitter(0.015, 5).vary(0.06, 3)
    cape = extrude([(-0.5, 1.25), (0.5, 1.25), (0.65, 0.0), (-0.65, 0.0)], 0.06, P['eis3'], 'ice').t(0, 0, -0.33)
    m = ped + (body + cape).s(1.35).t(0, 1.55, 0)
    snow_on(m, 0.7, 0.3)
    a.add(m)
    return a


@asset
def brunnen():
    a = Asset('RF_Brunnen', 'Gefrorener Brunnen', G, 'Hofbrunnen, das Wasser ist mitten im Sprung gefroren, Durchmesser 4 m', dur=8)
    basin = lathe([(1.7, 0), (2.0, 0.1), (2.0, 0.7), (1.85, 0.8), (1.75, 0.8), (1.75, 0.35), (0, 0.35)], 12, P['stein'], cap0=True, cap1=False).vary(0.05, 1)
    ice = disc(1.76, 12, P['eis3'], 'ice', 0.6)
    col = lathe([(0.35, 0.35), (0.25, 0.6), (0.2, 1.6), (0.7, 1.75), (0.75, 1.9), (0.5, 1.95), (0.15, 2.0), (0.12, 2.6)], 8, P['weiss'])
    m = basin + ice + col
    frozen = M()
    for k in range(8):
        ang = k * 45
        arc = tube([(0.3, 2.3, 0), (0.75, 2.4, 0), (1.15, 1.8, 0), (1.3, 0.75, 0)], 0.1, 5, P['eis2'], 'ice', r_end=0.04).r(0, ang, 0)
        frozen = frozen + arc
    frozen = frozen + crystal(0.18, 0.9, 6, 0.4, 0.1, P['eis2'], 'ice').t(0, 2.5, 0)
    for k in range(10):
        ang = k * 36 + 10
        frozen = frozen + icicles([0], 1.85, [0.35 + 0.15 * (k % 3)], 0.05, 4).t(0, 0, 0.72).r(0, ang, 0)
    snow_on(m, 0.7, 0.4)
    a.add(m, frozen)
    orb = ico(0.22, 1, P['rune'], 'rune')
    a.part(orb.t(0, 3.2, 0), (0, 3.2, 0), combo(bob(0.12, 2), pulse(0.12, 4)), 'schweben')
    return a


@asset
def bodenplatte():
    a = Asset('RF_Bodenplatte', 'Runenplatte', G, 'Bodenmosaik 4 × 4 m mit eingelegter Schneeflocke, leuchtende Fugen')
    m = M()
    for i in range(4):
        for j in range(4):
            t = box(0.96, 0.12, 0.96, P['stein'] if (i + j) % 2 else P['stein2']).t(-1.5 + i, 0, -1.5 + j).vary(0.04, i * 4 + j)
            m = m + t
    m = m + box(4.05, 0.08, 4.05, P['rune'], 'rune')
    star = M()
    for k in range(6):
        star = star + box(0.12, 0.02, 1.7, P['weiss']).t(0, 0.12, 0.85).r(0, k * 60, 0)
    m = m + star + torus(1.75, 0.05, 24, 3, P['gold'], 'gold').s(1, 0.4, 1).t(0, 0.12, 0)
    a.add(m)
    return a


@asset
def siegel():
    a = Asset('RF_Siegel', 'Frostsiegel', G, 'Eines der drei Siegel, die das Tor verschließen: Runenobelisk mit kreisenden Ringen, 5,2 m', dur=8)
    base = lathe([(1.6, 0), (1.6, 0.3), (1.2, 0.45), (1.2, 0.7)], 8, P['stein3']).vary(0.05, 2)
    for k in range(8):
        base = base + box(0.25, 0.06, 0.4, P['rune'], 'rune').t(0, 0.31, 1.35).r(0, k * 45 + 22.5, 0)
    ob = lathe([(0.55, 0.7), (0.5, 1.0), (0.36, 3.6), (0, 4.4)], 4, P['stein'], phase=0.5).vary(0.05, 3)
    runes = M()
    for k in range(4):
        for j in range(3):
            runes = runes + box(0.2, 0.32, 0.05, P['rune'], 'rune').t(0, 1.4 + j * 0.75, 0.4 - j * 0.04).r(0, k * 90 + 45, 0)
    m = base + ob + runes
    snow_on(m, 0.65, 0.3)
    a.add(m)
    r1 = torus(1.15, 0.05, 20, 4, P['rune'], 'rune')
    for k in range(6): r1 = r1 + crystal(0.08, 0.3, 4, 0.5, 0.5, P['runeh'], 'rune').r(90, 0, 0).t(0, 0, 1.15).r(0, k * 60, 0)
    r2 = torus(0.85, 0.04, 16, 4, P['gold'], 'gold')
    a.part(r1.r(15, 0, 0).t(0, 2.4, 0), (0, 2.4, 0), spin((0, 1, 0), 1), 'drehen')
    a.part(r2.r(-20, 0, 10).t(0, 3.3, 0), (0, 3.3, 0), spin((0, 1, 0), -2), 'drehen')
    top = crystal(0.22, 0.7, 6, 0.4, 0.4, P['runeh'], 'rune').t(0, -0.35, 0)
    a.part(top.t(0, 4.9, 0), (0, 4.9, 0), combo(spin((0, 1, 0), 1), bob(0.12, 2)), 'schweben')
    return a


@asset
def siegelbruch():
    a = Asset('RF_SiegelBruch', 'Gebrochenes Siegel', G, 'Siegel nach dem Brechen: gespaltener Obelisk, erloschene Runen')
    base = lathe([(1.6, 0), (1.6, 0.3), (1.2, 0.45), (1.2, 0.7)], 8, P['stein3']).vary(0.05, 2)
    stump = lathe([(0.55, 0.7), (0.5, 1.0), (0.42, 2.2), (0.2, 2.5)], 4, P['stein'], phase=0.5).jitter(0.08, 4)
    top = lathe([(0.42, 0), (0.36, 1.4), (0, 2.2)], 4, P['stein'], phase=0.5).jitter(0.06, 5).r(0, 0, 78).t(1.9, 0.45, 0.6)
    m = base + stump + top
    for i in range(6):
        m = m + rock(0.18 + 0.04 * i, 0, 0.8, 0.3, i + 3, P['stein2']).t(np.cos(i * 1.1) * 1.7, 0, np.sin(i * 1.1) * 1.7)
    m = m + torus(1.15, 0.05, 20, 4, P['metall2']).r(70, 0, 20).t(-1.0, 0.5, -0.6)
    snow_on(m, 0.55, 0.3)
    a.add(m)
    return a


@asset
def portal():
    a = Asset('RF_Portal', 'Heimkehrportal', G, 'Eisring mit Wirbel, erscheint nach dem Sieg. Innendurchmesser 3 m', dur=6)
    ring = torus(1.75, 0.28, 20, 6, P['eis'], 'ice').r(90, 0, 0).jitter(0.04, 2)
    for k in range(10):
        ring = ring + crystal(0.12, 0.6 + 0.25 * (k % 3), 5, 0.4, 0.2, P['eis2'], 'ice').t(0, 1.85, 0).r(0, 0, k * 36)
    ring = ring.t(0, 2.05, 0)
    base = box(4.4, 0.35, 1.6, P['stein3']).vary(0.05) + box(3.8, 0.3, 1.3, P['stein']).t(0, 0.35, 0)
    for sx in (-1, 1): base = base + crystal(0.3, 1.4, 6, 0.4, 0.1, P['eis2'], 'ice').r(0, 0, sx * -12).t(sx * 1.8, 0.4, 0)
    snow_on(base, 0.7)
    a.add(base, ring)
    sw = M()
    for k in range(3):
        sw = sw + torus(0.5 + k * 0.42, 0.06, 18, 3, P['rune'] if k != 1 else P['violett'], 'rune' if k != 1 else 'aurora', arc=250).r(90, 0, 0).r(0, 0, k * 120)
    sw = sw + disc(1.62, 16, P['eis3'], 'rune').r(90, 0, 0).t(0, 0, -0.03)
    a.part(sw.t(0, 2.05, 0), (0, 2.05, 0), spin((0, 0, 1), -2), 'drehen')
    return a


@asset
def eisbruecke():
    a = Asset('RF_Eisbruecke', 'Eisbrücke', G, 'Gewölbte Eisbrücke über die Gletscherspalte, 12 m lang, 3 m breit')
    L, W = 12.0, 3.0
    m = M()
    n = 12
    for i in range(n):
        x0 = -L / 2 + i * L / n; x1 = x0 + L / n
        y0 = 1.2 * np.cos(x0 / L * np.pi); y1 = 1.2 * np.cos(x1 / L * np.pi)
        seg = box(L / n + 0.05, 0.6, W, P['eis'] if i % 2 else P['eis3'], 'ice', center_y=True)
        seg.r(0, 0, np.degrees(np.arctan2(y1 - y0, x1 - x0))).t((x0 + x1) / 2, (y0 + y1) / 2, 0)
        m = m + seg
        for sz in (-1, 1):
            m = m + crystal(0.12, 0.6 + 0.3 * ((i * 3 + sz) % 3), 5, 0.4, 0.2, P['eis2'], 'ice').t((x0 + x1) / 2, (y0 + y1) / 2 + 0.25, sz * W * 0.45)
    under = M()
    for i in range(14):
        x = -L / 2 + 0.6 + i * (L - 1.2) / 13
        y = 1.2 * np.cos(x / L * np.pi) - 0.3
        under = under + lathe([(0.1, 0), (0.07, -0.5), (0, -1.0 - 0.6 * ((i * 5) % 3))], 5, P['eis2'], 'ice').t(x, y, (i % 2 - 0.5) * W * 0.7)
    m.jitter(0.04, 3)
    snow_on(m, 0.8, 0.5)
    a.add(m, under)
    return a
