"""Die 17 Angriffseffekte der Reifkrone. Gleiche IDs, Phasen, Dauern und Ausrichtung wie die alten (raureif/Quelle/m_angriffe.py), Formen und Bewegung neu.
Bau: python3 fx_frost.py ZIELORDNER [id,id] – schreibt je Effekt <id>.glb (PC) und <id>_mobil.glb (Quest) samt json."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fx_kern as K
from fx_kern import *

ALL = []
fx = lambda f: (ALL.append(f), f)[1]
S1 = np.ones(3)
cs = lambda a: (np.cos(a), np.sin(a))


def treffer(add, R=0.6, seed=1, t1=0.16, t2=0.55, a=0.7, flocke_=True):
    """Aufblitzen am Treffpunkt: Lichtball, Stern aus Lichtnadeln, große Schneeflocke, die sich ausdehnt."""
    add(puff(R, LICHT, a, seed, je(32, 10), je(8, 3)), True, lambda u: {'s': (0.2 + 1.1 * out(u / t1)) * (1 - ease((u - t1) / (t2 - t1))) + 1e-4, 'r': (0, 70 * u, 0)})
    n = je(12, 5); add(total([strahl(R * (1.5 if k % 2 else 1.0), R * 0.045, WEISS, 0.9, seed + k).r(90 + 28 * np.sin(k * 2.4), k * 360 / n, 0) for k in range(n)]), True, lambda u: {'s': (0.25 + 0.95 * out(u / t1)) * (1 - ease((u - t1 * 0.9) / (t2 * 0.6))) + 1e-4, 'r': (0, 25 * u, 12 * u)})
    if flocke_: add(flocke(R * 1.05, seed + 40, 'held', 0.95), True, lambda u: {'s': (0.15 + 1.0 * out(u / (t1 * 1.6))) * (1 - ease((u - t1 * 1.6) / (t2 * 0.8))) + 1e-4, 'r': (0, 0, 90 * out(u))})


def laden(f, dur, R=0.23, seed=1, n=None, kern=True, dreh=1.0):
    """Aufladen (cast): Reif strömt in Schrauben zusammen, ein Eiskern wächst, Flocken kreisen, am Ende ein Blitz."""
    add = f.phase('cast', dur); r = rnd(seed); n = n or je(26, 9)
    if kern: add(eisblock(R * 0.5, seed, 18, je(3, 1), st=EIS), False, lambda u: {'s': pop(u, 0.05, 0.55, 0.82, 1.0) * (1 + 0.06 * np.sin(u * 50)) + 1e-4, 'r': (200 * u, 340 * u * dreh, 0)})
    add(puff(R * 1.5, LICHT, 0.75, seed, je(32, 10), je(8, 3)), True, lambda u: {'s': 0.12 + 0.75 * ease(u / 0.8) + 0.55 * pop(u, 0.74, 0.86, 0.88, 1.0) - 0.8 * ease((u - 0.9) / 0.1), 'r': (0, 90 * u, 160 * u)})
    for k in range(je(3, 2)): add(flocke(R * (1.7 - 0.35 * k), seed + k, 'held', 0.9), True, lambda u, k=k: {'s': pop(u, 0.06 * k, 0.4 + 0.1 * k, 0.75, 1.0) + 1e-4, 'r': (35 * k, 50 * k, (240 if k % 2 else -300) * u * dreh)})
    for k in range(n):
        d = r.normal(size=3); d /= np.linalg.norm(d); s0 = r.uniform(0, 0.5); an = r.uniform(0, TAU); q = R * r.uniform(2.6, 4.2); w = 3.2 * dreh; m = splitter(R * 0.5, R * 0.07, seed + k) if k % 3 == 0 else strahl(R * 0.75, R * 0.05, WEISS, 0.95)
        def fn(u, s0=s0, an=an, q=q, h=d[2]):
            x = np.clip((u - s0) / 0.42, 0, 1); rr = q * (1 - ease(x)) + 0.02; a = an + w * ease(x); return {'t': (np.cos(a) * rr, np.sin(a) * rr, h * R * 2.2 * (1 - x)), 'r': (0, 0, np.degrees(a) + 60), 's': pop(x, 0, 0.18, 0.7, 1.0) + 1e-4}
        add(m, k % 3 != 0, fn)
    return add


# ====================================================================== Frostwolf
@fx
def wolfsbiss():
    f = FX('wolfsbiss', 'Frostbiss', 'FrostWolf', 'Nahkampf', 'Zwei Kiefer aus Eis klappen nach vorn (-Z) zu: gebogene Reißzähne, Lichtspuren hinter den Zähnen, beim Zuschnappen springen Splitter, Schneeflocke und Reif ab (impact).'); add = f.phase('impact', 0.5)
    n = je(13, 5)
    for sy in (1, -1):
        ms = []; a = np.radians(np.linspace(-78, 78, n))
        for k, w in enumerate(a):
            gr = 1.0 + 0.9 * np.exp(-((abs(np.degrees(w)) - 30) / 13) ** 2) - 0.25 * abs(w); L = 0.17 * gr; m = kristall(L, 0.036 * (0.8 + 0.3 * gr), k + 9 * (sy > 0), 6, EIS, 0.86, je(4, 2)); m.V[:, 2] += 0.5 * m.V[:, 1] ** 2 / L; ms.append(m.r(180 if sy > 0 else 0, 0, 0).t(0, 0, -0.44).r(0, -np.degrees(w), 0))
        kiefer = total(ms); p = np.radians(np.linspace(-88, 88, je(40, 9)))
        def fn(u, sy=sy): zu = out(u / 0.24); return {'t': (0, sy * (0.15 + 0.17 * (1 - zu) - 0.03 * np.sin(np.pi * np.clip((u - 0.24) / 0.2, 0, 1))), 0.1), 'r': (sy * 52 * (1 - feder(u, 0.0, 0.26)), 0, 0), 's': (0.75 + 0.25 * out(u / 0.12)) * (1 - ease((u - 0.62) / 0.34)) + 1e-4}
        add(kiefer, False, fn); add(schneide(0.475, 0.085, 178, 0.045, EIS, je(36, 6), 0.75).t(0, sy * 0.012, 0), False, fn)
        g = [sichel(0.62, 0.16, 26 + 5 * (k % 3), LICHT, 0.75, je(18, 5), je(7, 3), seed=k).r(0, 0, 90 * sy).t(0, 0, 0.12).r(0, w, 0) for k, w in enumerate(np.linspace(-56, 56, je(7, 2)))]
        add(total(g), True, lambda u, sy=sy: {'r': (sy * 60 * (1 - out(u / 0.26)) - sy * 14, 0, 0), 's': pop(u, 0.02, 0.12, 0.22, 0.5) + 1e-4})
    add(puff(0.55, LICHT, 0.6, 3, je(32, 10), je(8, 3)).t(0, 0, -0.32), True, lambda u: {'s': pop(u, 0.14, 0.26, 0.28, 0.65) + 1e-4}); add(flocke(0.5, 7, 'held').t(0, 0, -0.5), True, lambda u: {'s': pop(u, 0.18, 0.36, 0.42, 0.85) + 1e-4, 'r': (0, 0, 60 * u)})
    splitterregen(add, je(18, 4), 0.95, 3, 0.17, 0.8, 0.8, 0.2, 1.0); funken(add, je(16, 2), 1.05, 5, 0.14, 0.8, 0.6, 0.2, 0.9)
    if not LEICHT: reifnebel(add, 5, 0.5, 9, 0.22, 0.2, 0.17, t0=0.2)
    return f


@fx
def frostgeheul():
    f = FX('frostgeheul', 'Frostgeheul', 'FrostWolf', 'Ruf', 'Das Heulen wird sichtbar: Polarlicht-Vorhänge und gezackte Kältewellen laufen nach außen (Radius 1), Eisblumen wachsen über den Boden, Flocken steigen in Schrauben (area, einmalig).'); add = f.phase('area', 1.6)
    for k in range(je(4, 3)):
        def fn(u, k=k): x = np.clip((u - 0.13 * k) / 0.52, 0, 1); return {'s': np.array([1, 1.3 * (1 - ease((x - 0.25) / 0.75)), 1]) * (0.06 + 0.92 * out(x)) * (0 < x < 0.995) + 1e-4, 'r': (0, 40 * x * (1 if k % 2 else -1), 0)}
        add(vorhang(1.0, 0.34 - 0.05 * k, POLAR, 0.62, je(144, 32), je(9, 3), k + 1, 0.06, 11 + k), True, fn); stoss(add, welle(0.99, 0.20, LICHT, 0.7, je(144, 48), je(8, 3), 0.03, je(36, 24), 0.05, 0.03, k), 0.06, 0.98, 0.13 * k, 0.13 * k + 0.6, 0.13 * k + 0.28, 0.13 * k + 0.6, 1.0, 40 * (1 if k % 2 else -1))
    add(eisblume(je(14, 8), 5, 0.96, 0.75, LICHT, 0.06, breite=0.013), True, lambda u: {'s': np.array([1, 1, 1]) * (0.05 + 0.95 * out(u / 0.5)), 't': (0, -0.06 * ease((u - 0.72) / 0.28), 0)}); add(boden(0.95, POLAR, 0.35, 0.012, n=je(48, 14)), True, lambda u: {'s': pop(u, 0, 0.35, 0.5, 1.0) + 1e-4})
    for k in range(je(5, 3)): add(band(1.4, 0.75, 0.10, 0.5, 0.07, POLAR, 0.6, k * TAU / je(5, 3), je(54, 18), je(9, 3), 0.02, k), True, lambda u: {'r': (0, -330 * u, 0), 's': np.array([1 + 0.5 * u, 1, 1 + 0.5 * u]) * pop(u, 0, 0.2, 0.45, 0.9) + 1e-4})
    flockentanz(add, je(30, 12), 1.0, 3, 0.042, 0.55, 0.02, je(8, 0), 1.6); return f


# ====================================================================== Frostritter
@fx
def eisklinge():
    f = FX('eisklinge', 'Eisklinge', 'FrostKnight', 'Nahkampf', 'Schwerthiebe: senkrechte Eisspur von oben nach vorn unten (cast), waagerechter Rundhieb (area, Radius 1, Höhe 0 = Brusthöhe im Spiel), Treffer mit Kristallblüte (impact).'); add = f.phase('cast', 0.45)
    hoch = lambda m: m.r(0, 0, -90).s(0.76)   # XZ-Bogen in die YZ-Ebene: Kopf der Spur nach unten
    fn = lambda d, e=0.42: (lambda u: {'r': (118 - 134 * out((u - d) / 0.72), 0, 0), 's': (0.9 + 0.1 * out(u / 0.4)) * ease((u - d) / 0.08)}, e, 0.92)
    hieb(add, hoch(schneide(1.34, 0.22, 96, 0.04, EIS, je(64, 14))), False, fn(0.0, 0.46)); hieb(add, hoch(sichel(1.38, 0.62, 150, LICHT, 0.9, je(84, 26), je(17, 5), 0.0, 2)), True, fn(0.0, 0.52)); hieb(add, hoch(sichel(1.12, 0.34, 120, POLAR, 0.7, je(64, 12), je(13, 3), 0.25, 4)), True, fn(0.05, 0.5))
    if not LEICHT: hieb(add, hoch(sichel(1.44, 0.12, 165, WEISS, 0.9, 84, 7, 0.0, 6)), True, fn(0.02, 0.4))
    r = rnd(3)
    for k in range(je(22, 10)):
        w = r.uniform(-0.35, 1.9); s0 = 0.05 + 0.2 * (w + 0.35) / 2.25; v = r.uniform(0.15, 0.45); x = r.uniform(-0.14, 0.14); L = r.uniform(0.08, 0.17); m = splitter(L, L * 0.17, k) if k % 2 else flocke(L * 0.6, k)
        add(m, k % 2 == 0, lambda u, w=w, s0=s0, v=v, x=x, k=k: (lambda q: {'t': (x * (1 + 2 * q), np.cos(w) * (1.0 + v * q) - 0.35 * q * q, -np.sin(w) * (1.0 + v * q)), 'r': (300 * q, 200 * q, 60 * k), 's': (u > s0) * (1 - ease((q - 0.4) / 0.6)) + 1e-4})(np.clip((u - s0) / 0.65, 0, 1)))
    add = f.phase('area', 0.55); Y = 0.0
    dreh = lambda d, e, s=0.62: (lambda u: {'t': (0, Y, 0), 'r': (0, 170 - 340 * out((u - d) / 0.72), 0), 's': (s + (1 - s) * out(u / 0.35)) * ease((u - d) / 0.06)}, e, 0.94)
    hieb(add, schneide(0.97, 0.12, 110, 0.022, EIS, je(64, 14)), False, dreh(0, 0.5)); hieb(add, sichel(1.0, 0.36, 215, LICHT, 0.9, je(110, 34), je(17, 5), 0.12, 3), True, dreh(0, 0.55)); hieb(add, sichel(0.86, 0.26, 180, POLAR, 0.6, je(84, 14), je(13, 3), -0.35, 8), True, dreh(0.05, 0.6))
    add(welle(1.0, 0.16, LICHT, 0.5, je(120, 24), je(7, 3), 0.0, je(40, 12), 0.05), True, lambda u: {'t': (0, Y - 0.05, 0), 's': (0.5 + 0.55 * out((u - 0.15) / 0.6)) * pop(u, 0.1, 0.25, 0.45, 1.0) + 1e-4})
    r = rnd(7)
    for k in range(je(30, 14)):
        w = np.radians(150 - 300 * (k + r.uniform(0, 1)) / je(30, 14)); s0 = 0.04 + 0.34 * (k / je(30, 14)); v = r.uniform(0.05, 0.3); L = r.uniform(0.06, 0.13); m = splitter(L, L * 0.17, k + 20).r(0, 0, 80) if k % 3 else flocke(L * 0.55, k); hh = r.uniform(-0.1, 0.16)
        add(m, k % 3 == 0, lambda u, w=w, s0=s0, v=v, hh=hh, k=k: (lambda q: {'t': (-np.sin(w) * (0.92 + v * q), Y + hh * q * 2 - 0.4 * q * q, -np.cos(w) * (0.92 + v * q)), 'r': (240 * q, 57.3 * w + 260 * q, 0), 's': (u > s0) * (1 - ease((q - 0.45) / 0.55)) + 1e-4})(np.clip((u - s0) / 0.55, 0, 1)))
    add = f.phase('impact', 0.5); treffer(add, 0.5, 5); r = rnd(9)
    for k in range(je(11, 8)): d = r.normal(size=3); h = r.uniform(0.28, 0.5); d /= np.linalg.norm(d); add(kristall(h, 0.045, k + 3, 6, EIS, 0.6, je(4, 2)).hin(d), False, lambda u, k=k: {'s': np.array([1, 1, 1]) * (feder(u, 0.01 * (k % 4), 0.22) * (1 - ease((u - 0.42) / 0.2))) + 1e-4})
    splitterregen(add, je(18, 9), 1.05, 15, 0.18, 0.7, 0.9, 0.12, 1.0); funken(add, je(18, 4), 1.2, 17, 0.16, 0.8, 0.5); return f


# ====================================================================== Schneegeist
def atemkegel(add, R, st, n, seed, a, k0, dreh=1, wog=0.05):
    """Weich hängender Windstrom entlang -Z (Länge 1, Endradius R): drei Gelenke drehen und wogen versetzt, der Strom schlängelt sich."""
    g = rnd(seed); nu, nv = je(34, 8), je(7, 3); ms = []
    for i in range(n):
        t = np.linspace(0, 1, nu)[:, None]; v = np.linspace(-1, 1, nv); an = i / n * TAU + g.uniform(-0.2, 0.2) + (1.6 + g.uniform(-0.4, 0.4)) * t * k0; r = (0.05 + 0.95 * t ** 1.15) * R * g.uniform(0.35, 1.0); b = (0.22 + 0.5 * t) * je(0.62, 0.85); aa = an + v * b
        V = np.stack([np.cos(aa) * r, np.sin(aa) * r, -t * g.uniform(0.88, 1.0) + 0 * v], -1).reshape(-1, 3); T = np.repeat(t[:, 0], nv); W = np.tile(v, nu); s = 0.5 + 0.5 * np.sin(W * 7 + 4 * np.sin(T * 5) + i) ** 2 if nv > 5 else 1; ms.append(Netz(V, gitter(nu, nv), ramp(np.clip(T * 0.8 + np.abs(W) * 0.2, 0, 1), st), a * np.minimum(1, T * 9) * (1 - T) ** 0.75 * (1 - np.abs(W) ** 1.7) * s))
    m = total(ms); z = np.clip(-m.V[:, 2], 0, 1); W = np.stack([np.clip(1 - 2 * z, 0, 1), 1 - np.abs(2 * z - 1), np.clip(2 * z - 1, 0, 1)], 1) + 1e-6
    add(m, True, haut=(W, [lambda u, j=j: {'r': (0, 0, dreh * 360 * u + 16 * np.sin(TAU * (u - j * 0.22))), 't': (wog * j * R * 2 * np.sin(TAU * (u - j * 0.25)), wog * j * R * 2 * np.cos(TAU * (u - j * 0.25)), 0), 's': np.array([1 + 0.08 * np.sin(TAU * (2 * u - j * 0.3))] * 2 + [1])} for j in range(3)]))


def flockenstrom(add, n, R, seed, r0=0.05, k=1, held=4, split=3):
    """Flocken und Splitter ziehen den Kegel entlang (nahtlose Schleife)."""
    g = rnd(seed)
    for i in range(n):
        o = (i * 0.61803) % 1; an = i * 2.39996; sp = R * np.sqrt((i % 11 + 0.5) / 11); w = g.uniform(-1, 1); q = g.uniform(0.7, 1.5); m = splitter(r0 * 2.6 * q, r0 * 0.42 * q, i + seed).r(-90, 0, 0) if i % split == 0 else flocke(r0 * q, i + seed, 'held' if i < held else 'klein')
        add(m, i % split != 0, lambda u, o=o, an=an, sp=sp, w=w, i=i: (lambda v: {'t': (np.cos(an + w * v * 2) * sp * v, np.sin(an + w * v * 2) * sp * v, -1.02 * v), 'r': (0, 0, 360 * v * w) if i % split == 0 else (30 * np.sin(TAU * v), 40 * np.cos(TAU * v), 360 * v * w), 's': pfad(v, 0.16) * (0.5 + 0.9 * v)})(lauf(u, o, k)))


@fx
def geisterhauch():
    f = FX('geisterhauch', 'Geisterhauch', 'SnowWraith', 'Kegel', 'Eisiger Atem: Reif sammelt sich (cast), dann ein wogender Strom aus Geisterschleiern, Schneeflocken und Nebel als Kegel nach -Z, 1 m lang, Endradius 0,3 (area, Schleife); Klauenhieb mit drei Eiskrallen (impact).'); laden(f, 0.5, 0.22, 11); add = f.phase('area', 1.0, True)
    atemkegel(add, 0.30, POLAR, je(9, 7), 3, je(0.5, 0.95), 1, 1); atemkegel(add, 0.20, LICHT, je(6, 4), 8, je(0.55, 0.95), -1.3, -1, 0.03)
    for k in range(je(3, 1)):   # Geisterfratzen aus Nebel lösen sich vom Mund und verwehen
        m = scheibe(0.16, NEBEL, je(36, 12), je(8, 3), 0.7, 1.1, 0.14, k + 2); V = m.V
        if not LEICHT:
            for x, y, rx, ry in ((-0.055, 0.03, 0.026, 0.036), (0.055, 0.03, 0.026, 0.036), (0, -0.055, 0.034, 0.05)): m.A *= np.clip(((V[:, 0] - x) / rx) ** 2 + ((V[:, 1] - y) / ry) ** 2 - 0.55, 0, 1)
        add(m, True, lambda u, k=k: (lambda v: {'t': (0.05 * np.sin(TAU * v + k * 2), 0.04 * np.cos(TAU * v + k), -0.95 * v), 's': np.array([1, 1.25, 1]) * (0.35 + 1.6 * v) * pfad(v, 0.2), 'r': (0, 0, 14 * np.sin(TAU * v + k))})(lauf(u, k / je(3, 1))))
    for k in range(je(9, 4)): add(wolke(0.13, NEBEL, je(0.20, 0.42), k + 5), True, lambda u, k=k: (lambda v: {'t': (np.cos(k * 2.4) * 0.17 * v, np.sin(k * 2.4) * 0.17 * v, -0.98 * v), 's': (0.3 + 1.7 * v) * pfad(v, 0.2), 'r': (0, 0, 180 * v)})(lauf(u, k * 0.618)))
    flockenstrom(add, je(34, 14), 0.28, 21, 0.026, 1, 6); add = f.phase('impact', 0.45)
    for k in range(3):
        y = (k - 1) * 0.15; r = 0.42 - 0.05 * abs(k - 1); fn = (lambda u, k=k, y=y: {'t': (0.05 * (k - 1), y, 0.16), 'r': (0, 78 - 130 * out((u - 0.05 * k) / 0.45), 28), 's': ease((u - 0.05 * k) / 0.08)}, 0.42 + 0.04 * k, 0.88 + 0.03 * k)
        hieb(add, schneide(r, 0.06, 74, 0.015, EIS, je(34, 9)), False, fn); hieb(add, sichel(r + 0.012, 0.16, 128, POLAR, 0.95, je(52, 14), je(11, 4), 0.1, k), True, fn)
    add(flocke(0.42, 3, 'held', 0.8).t(0, 0, -0.26), True, lambda u: {'s': pop(u, 0.15, 0.35, 0.45, 0.95) + 1e-4, 'r': (0, 0, -70 * u)}); splitterregen(add, je(14, 5), 0.7, 9, 0.12, 0.7, 0.7, 0.12); flockentanz(add, je(10, 3), 0.7, 12, 0.045, 0.3, 0.1, 2); return f


# ====================================================================== Frostlaterne
@fx
def frostfunke():
    f = FX('frostfunke', 'Frostfunke', 'FrostLantern', 'Geschoss', 'Irrlicht der Frostlaterne: Aufladen (cast), Eiskern in lodernder Kaltflamme mit Schweif nach +Z und kreisenden Flocken (flight, Spitze bei 0), Aufplatzen in Flammenblüte und Ring (impact).'); laden(f, 0.55, 0.23, 21, dreh=-1.0); add = f.phase('flight', 0.6, True)
    add(eisblock(0.105, 4, 16, je(3, 2), st=EIS), False, lambda u: {'r': (0, 0, 360 * u), 's': 1 + 0.06 * np.sin(2 * TAU * u)}); add(puff(0.30, LICHT, 0.5, 5, je(32, 10), je(8, 3)), True, lambda u: {'s': 1 + 0.10 * np.sin(2 * TAU * u), 'r': (0, 0, -360 * u)})
    for k in range(je(8, 5)): add(zunge(1.12 - 0.12 * (k % 3), 0.13, [(0, '#8fe6ff'), (0.3, '#3aa8f0'), (0.7, '#2a62d0'), (1, '#4a34b0')] if k % 2 else POLAR, je(0.22, 0.45), k + 3, je(22, 7), je(7, 3), je(3, 2), 0.13, je(0.7, 0)).r(90, 0, 0).t(0.05 * np.cos(k * 2.4), 0.05 * np.sin(k * 2.4), -0.10), True, lambda u, k=k: {'r': (0, 0, 360 * u * (1 if k % 2 else -1)), 's': np.array([1, 1, 1 + 0.13 * np.sin(2 * TAU * u + k * 1.3)])})
    for k in range(je(2, 1)): add(flocke(0.24, k + 2, 'held', 0.8), True, lambda u, k=k: {'t': (0, 0, 0.02 + 0.16 * k), 'r': (0, 0, 360 * u * (1 if k % 2 else -1) + 20 * k), 's': 1 - 0.22 * k})
    for k in range(je(16, 8)): add(flocke(0.032, k) if k % 2 else strahl(0.12, 0.011).r(90, 0, 0), True, lambda u, k=k: (lambda v: {'t': (np.cos(k * 2.4 + 5 * v) * (0.13 + 0.05 * v), np.sin(k * 2.4 + 5 * v) * (0.13 + 0.05 * v), 1.25 * v), 's': 1.4 * (1 - v) * min(1, v * 9) + 1e-4, 'r': (0, 0, 360 * v)})(lauf(u, k * 0.618)))
    add = f.phase('impact', 0.5); treffer(add, 0.62, 7); stoss(add, welle(1.0, 0.22, LICHT, 0.8, je(96, 36), je(8, 3), 0.0, je(28, 18), 0.10), 0.15, 1.1, 0, 0.61, 0.29, 0.83, 1.2)
    for k in range(je(13, 7)): add(zunge(0.62, 0.13, LICHT if k % 3 else POLAR, 0.7, k + 30, je(14, 5), je(7, 3), 2, 0.2, je(0.3, 0)).r(25 + 55 * ((k * 0.618) % 1), k * 137.5, 0), True, lambda u, k=k: {'s': np.array([1, 1, 1]) * pop(u, 0.012 * (k % 4), 0.2, 0.28, 0.85) + 1e-4, 'r': (0, 30 * u, 0)})
    splitterregen(add, je(12, 7), 0.85, 11, 0.13, 0.7, 0.8); flockentanz(add, je(12, 3), 0.9, 14, 0.05, 0.35, 0.05, 3); return f


# ====================================================================== Eisskorpion
@fx
def eisstachel():
    f = FX('eisstachel', 'Eisstachel', 'IceScorpion', 'Geschoss', 'Gespuckter Eisdorn mit Widerhaken, gedrehter Frostspur und Giftreif (flight, Spitze nach -Z) und Stich: Kristallblüte mit Ring und Splittern (impact).'); add = f.phase('flight', 0.5, True); dorn = kristall(0.66, 0.06, 5, 6, EIS, 0.72, je(6, 2), True).r(-90, 0, 0).t(0, 0, 0.12)
    haken = [kristall(0.17, 0.02, k + 2, 5, EIS, 0.8, je(3, 2)).r(52, 0, 0).t(0, 0.045, -0.10 + 0.13 * (k // 3)).r(0, 0, 120 * k + 60 * (k // 3)) for k in range(je(9, 3))]; add(total([dorn] + haken), False, lambda u: {'r': (0, 0, 360 * u)})
    for k in range(je(3, 2)): m = band(1.5, 0.95, 0.05, 0.13, 0.05, LICHT if k % 2 else POLAR, 0.85, k * TAU / je(3, 2), je(48, 12), je(7, 3), 0, k).r(90, 0, 0); add(m, True, lambda u: {'r': (0, 0, -360 * u)})
    add(zunge(0.95, 0.12, LICHT, 0.6, 3, je(20, 6), je(7, 3), je(3, 2), 0.05).r(90, 0, 0).t(0, 0, -0.18), True, lambda u: {'r': (0, 0, 360 * u), 's': np.array([1, 1, 1 + 0.12 * np.sin(2 * TAU * u)])})
    for k in range(je(12, 5)): add(flocke(0.028, k) if k % 2 else splitter(0.07, 0.012, k).r(90, 0, 0), k % 2 == 1, lambda u, k=k: (lambda v: {'t': (np.cos(k * 2.4 + 6 * v) * (0.05 + 0.12 * v), np.sin(k * 2.4 + 6 * v) * (0.05 + 0.12 * v), 0.1 + 0.95 * v), 's': pfad(v, 0.2) * (1.4 - v), 'r': (0, 0, 360 * v)})(lauf(u, k * 0.618)))
    add = f.phase('impact', 0.45); treffer(add, 0.38, 4, 0.14, 0.5); r = rnd(6); n = je(13, 8)
    for k in range(n): h = r.uniform(0.24, 0.46); el = 20 + 62 * ((k * 0.618) % 1); add(kristall(h, 0.042, k + 5, 6, EIS, 0.62, je(5, 2)).r(el, k * 137.5, 0), False, lambda u, k=k: {'s': np.array([1, 1, 1]) * feder(u, 0.012 * (k % 5), 0.24) * (1 - ease((u - 0.58) / 0.4)) + 1e-4})
    stoss(add, welle(0.5, 0.12, LICHT, 0.85, je(72, 24), je(7, 3), 0.0, je(20, 12), 0.05), 0.2, 1.1, 0, 0.56, 0.29, 0.83, 1.2); splitterregen(add, je(14, 7), 0.7, 13, 0.11, 0.8, 0.8, 0.05); return f


# ====================================================================== Frostriese
def dornenkranz(add, n, R, seed, h0, h1, r0, t0=0.03, lauf_=0.10, weg=0.76, neig=20, st=EIS, streu=0.09, gruppen=None):
    """Eisdornen brechen reihum aus dem Boden, schwingen nach und versinken; je Dorn zwei kleine Nebenkristalle."""
    g = rnd(seed)
    for k in range(n):
        a = k / n * TAU + g.uniform(-0.12, 0.12); rr = R + g.uniform(-streu, streu); h = g.uniform(h0, h1); m = kristall(h, r0 * g.uniform(0.8, 1.25), seed * 7 + k, 6, st, 0.45, je(6, 2))
        if not LEICHT: m = total([m] + [kristall(h * g.uniform(0.35, 0.55), r0 * 0.55, seed * 7 + k + 50 * i, 6, st, 0.5, 4).r(16 + 8 * i, 150 * i + 40, 0).t(r0 * 1.1 * np.cos(2.2 * i), 0, r0 * 1.1 * np.sin(2.2 * i)) for i in (1, 2)])
        m = m.r(neig * g.uniform(0.6, 1.2), 90 - np.degrees(a), 0); s0 = t0 + lauf_ * rr + 0.05 * g.uniform(0, 1)
        add(m, False, lambda u, a=a, rr=rr, h=h, s0=s0: {'t': (np.cos(a) * rr, -h * 1.15 * (1 - min(1.08, feder(u, s0, s0 + 0.16))) - h * 1.2 * ease((u - weg) / (0.98 - weg)) - 0.02, np.sin(a) * rr), 's': np.array([1, 1, 1]) * (u >= s0 - 0.02) * (1 - 0.5 * ease((u - weg) / (0.98 - weg))) + 1e-4})


@fx
def riesenstampf():
    f = FX('riesenstampf', 'Riesenstampf', 'FrostGiant', 'Fläche', 'Stampfen: gezackte Schockwelle, Risse und Eisblumen im Boden, zwei Kränze aus Eisdornen brechen auf, Brocken fliegen (area, Radius 1) und Schneestaub (impact).'); add = f.phase('area', 1.2)
    stoss(add, welle(1.0, 0.32, LICHT, 0.95, je(144, 42), je(9, 4), 0.03, je(40, 21), 0.10, 0.07), 0.08, 1.03, 0, 0.48, 0.24, 0.63, 1.2); add(vorhang(1.0, 0.22, LICHT, 0.5, je(120, 22), je(7, 3), 3, 0.10, 13), True, lambda u: {'s': np.array([1, 1.7 * (1 - ease((u - 0.14) / 0.46)), 1]) * (0.08 + 0.94 * out((u - 0.03) / 0.45)) * (u < 0.6) + 1e-4})
    add(eisblume(je(15, 8), 9, 1.0, 0.95, LICHT, 0.04, breite=0.02), True, lambda u: {'s': S1 * (0.05 + 0.95 * out(u / 0.28)), 't': (0, -0.06 * ease((u - 0.78) / 0.2), 0)}); add(boden(1.0, LICHT, 0.45, 0.012, n=je(48, 14)), True, lambda u: {'s': pop(u, 0, 0.12, 0.5, 1.0) + 1e-4})
    dornenkranz(add, je(17, 13), 0.86, 3, 0.36, 0.62, 0.062); dornenkranz(add, je(9, 7), 0.5, 5, 0.22, 0.38, 0.05, 0.02, 0.08, 0.72, 14); r = rnd(4)
    for k in range(je(14, 8)): a = r.uniform(0, TAU); v = r.uniform(0.5, 1.1); up = r.uniform(0.5, 1.0); add(eisblock(r.uniform(0.03, 0.06), k, 12, je(2, 1)), False, lambda u, a=a, v=v, up=up: {'t': (np.cos(a) * v * min(1, u * 1.5), max(0.015, 4 * up * u * 1.4 * (0.72 - u * 1.4)), np.sin(a) * v * min(1, u * 1.5)), 'r': (500 * min(u, 0.55), 300 * min(u, 0.55), 0), 's': 1 - ease((u - 0.7) / 0.25) + 1e-4})
    splitterregen(add, je(16, 8), 1.1, 8, 0.13, 1.2, 1.0, 0.02, 0.8); 
    if not LEICHT: reifnebel(add, 9, 0.9, 40, 0.24, 0.22, 0.17)
    add = f.phase('impact', 0.7); reifnebel(add, je(14, 7), 0.85, 60, 0.36, 0.45, 0.20, [(0, '#a9cfe8'), (0.5, '#6d9fc8'), (1, '#36669e')], 0.0, 0.14); stoss(add, welle(0.95, 0.26, LICHT, 0.75, je(110, 36), je(8, 3), 0.02, je(30, 18), 0.09), 0.1, 1.1, 0, 0.56, 0.24, 0.73, 1.2)
    treffer(add, 0.45, 9, 0.12, 0.45, 0.5, False); splitterregen(add, je(16, 5), 1.0, 18, 0.15, 1.1, 1.0, 0.0, 0.95); flockentanz(add, je(18, 4), 1.05, 22, 0.05, 0.6, 0.0, 4); return f


@fx
def eisbrocken():
    f = FX('eisbrocken', 'Eisbrocken', 'FrostGiant', 'Geschoss', 'Eisbrocken mit Schneehaube: friert in der Hand aus Splittern zusammen (cast), taumelt mit Reifschweif (flight), zerschellt in Blöcke und Splitter (impact).'); block = lambda q=1.0: total([eisblock(0.42 * q, 5, 24, je(4, 2), 0.05)] + [kristall(0.30 * q, 0.06 * q, k + 4, 6, EIS, 0.5, je(5, 2)).t(0, 0.27 * q, 0).hin((np.cos(k * 2.4), 0.5 * np.sin(k * 1.7), np.sin(k * 2.4))) for k in range(je(8, 5))])
    add = f.phase('cast', 0.6); add(block(), False, lambda u: {'s': feder(u, 0.12, 0.85) * (u > 0.12) + 1e-4, 'r': (0, 200 * u, 0)}); add(puff(0.72, LICHT, 0.6, 2, je(36, 10), je(8, 3)), True, lambda u: {'s': 0.15 + pop(u, 0, 0.55, 0.7, 1.0), 'r': (0, 0, 120 * u)}); r = rnd(2)
    for k in range(je(24, 12)):
        d = r.normal(size=3); d /= np.linalg.norm(d); s0 = r.uniform(0, 0.35); L = r.uniform(0.14, 0.26)
        add(splitter(L, L * 0.2, k).hin(-d), False, lambda u, d=d, s0=s0: (lambda x: {'t': rot(0, 90 * x, 0) @ d * (1.15 - 0.85 * ease(x)), 'r': (0, 90 * x, 0), 's': pop(x, 0, 0.2, 0.8, 1.0) + 1e-4})(np.clip((u - s0) / 0.5, 0, 1)))
    for k in range(je(3, 2)): add(band(1.0, 0.9, 0.75, 0.45, 0.10, LICHT, 0.6, k * 2.09, je(48, 14), je(9, 3), -0.45, k), True, lambda u: {'r': (0, 420 * u, 0), 's': pop(u, 0, 0.3, 0.6, 1.0) + 1e-4})
    add = f.phase('flight', 0.8, True); add(block(), False, lambda u: {'r': (-360 * u, 0, 0)}); add(puff(0.62, LICHT, 0.34, 6, je(32, 10), je(7, 3)), True, lambda u: {'s': 1 + 0.05 * np.sin(2 * TAU * u), 'r': (0, 0, 360 * u)})
    for k in range(je(6, 4)): add(zunge(1.5 - 0.15 * (k % 3), 0.24, NEBEL if k % 2 else LICHT, 0.4, k + 13, je(18, 6), je(7, 3), 2, 0.10, je(0.4, 0)).r(90, 0, 0).t(0.22 * np.cos(k * 1.05), 0.22 * np.sin(k * 1.05), 0.05), True, lambda u, k=k: {'r': (0, 0, 360 * u * (1 if k % 2 else -1)), 's': np.array([1, 1, 1 + 0.1 * np.sin(2 * TAU * u + k)])})
    for k in range(je(20, 9)): m = splitter(0.12, 0.02, k) if k % 2 else flocke(0.055, k); add(m, k % 2 == 0, lambda u, k=k: (lambda v: {'t': (np.cos(k * 2.4) * (0.24 + 0.14 * v), np.sin(k * 2.4) * (0.24 + 0.14 * v) - 0.12 * v * v, 0.25 + 1.45 * v), 'r': (360 * v, 60 * k, 0), 's': pfad(v, 0.2) * (1.5 - v)})(lauf(u, k * 0.618)))
    add = f.phase('impact', 0.7); treffer(add, 0.72, 13, 0.12, 0.5, 0.6); r = rnd(19)
    for k in range(je(13, 8)):
        a = k * 2.39996; v = r.uniform(0.55, 1.15); up = r.uniform(0.35, 0.75); q = r.uniform(0.09, 0.2); w = r.uniform(-1, 1, 3) * 420
        def fn(u, a=a, v=v, up=up, q=q, w=w): x = np.clip(u / 0.7, 0, 1); return {'t': (np.cos(a) * v * out(x), max(-0.25 + q * 0.5, 4 * up * x * (0.85 - x)), np.sin(a) * v * out(x)), 'r': w * out(x), 's': 1 - ease((u - 0.7) / 0.28) + 1e-4}
        add(eisblock(q, k + 30, 14, je(3, 1), 0.05 if k % 3 == 0 else 0), False, fn)
    splitterregen(add, je(24, 12), 1.4, 17, 0.24, 0.8, 0.9); funken(add, je(16, 3), 1.5, 23, 0.18); stoss(add, welle(1.0, 0.26, LICHT, 0.7, je(110, 36), je(8, 3), -0.1, je(30, 18), 0.09), 0.12, 1.17, 0, 0.56, 0.26, 0.75, 1.2)
    if not LEICHT: reifnebel(add, 8, 0.75, 50, 0.3, 0.4, 0.17)
    return f


# ====================================================================== Frostkoloss (Boss)
@fx
def kolosshieb():
    f = FX('kolosshieb', 'Kolosshieb', 'FrostColossus', 'Nahkampf', 'Weiter Rundschlag: drei gestaffelte Eisklingen mit Strähnenspur ziehen von rechts nach links über die Front (-Z), Kristalle wachsen hinter der Klinge aus der Luft und zerspringen (area, Radius 1); Treffer (impact).'); add = f.phase('area', 0.7); Y = 0.0
    fn = lambda d, e, kipp=0: (lambda u: {'t': (0, Y, 0), 'r': (kipp, -125 + 232 * out((u - d) / 0.55), 0), 's': (0.8 + 0.2 * out(u / 0.3)) * ease((u - d) / 0.06)}, e, 0.90)
    sp = lambda m: m.s(-1, 1, 1)   # Kopf der Spur nach -X
    hieb(add, sp(schneide(0.99, 0.17, 84, 0.035, EIS, je(64, 14))), False, fn(0, 0.46)); hieb(add, sp(schneide(0.80, 0.09, 64, 0.02, TIEF, je(44, 9))).t(0, 0.10, 0), False, fn(0.04, 0.42)); hieb(add, sp(sichel(1.0, 0.46, 175, LICHT, 0.95, je(110, 34), je(19, 5), 0.10, 5)), True, fn(0, 0.52)); hieb(add, sp(sichel(0.84, 0.32, 150, POLAR, 0.75, je(84, 14), je(13, 3), 0.45, 9)), True, fn(0.05, 0.56))
    if not LEICHT: hieb(add, sp(sichel(1.03, 0.10, 190, WEISS, 0.9, 110, 7, 0, 2)), True, fn(0.015, 0.45))
    n = je(24, 13); r = rnd(5)
    for k in range(n):
        q = (k + 0.5) / n; w = np.radians(95 - 190 * q); s0 = 0.05 + 0.24 * q; h = r.uniform(0.14, 0.3); R = 0.9 + r.uniform(-0.05, 0.05); m = kristall(h, 0.032, k + 2, 6, EIS, 0.55, je(5, 2), True).r(-78 + r.uniform(-12, 12), -np.degrees(w), 0)
        add(m, False, lambda u, w=w, s0=s0, R=R: {'t': (np.sin(w) * (R + 0.16 * ease((u - 0.5) / 0.5)), Y - 0.35 * ease((u - 0.55) / 0.45) ** 2, -np.cos(w) * (R + 0.16 * ease((u - 0.5) / 0.5))), 's': S1 * feder(u, s0, s0 + 0.16) * (u > s0) * (1 - ease((u - 0.62) / 0.34)) + 1e-4})
    for k in range(je(26, 9)):
        q = r.uniform(0, 1); w = np.radians(95 - 190 * q); s0 = 0.06 + 0.24 * q; v = r.uniform(0.05, 0.3); hh = r.uniform(-0.15, 0.25); add(flocke(r.uniform(0.02, 0.045), k, 'held' if k < 5 else 'klein') if k % 2 else strahl(0.10, 0.009).r(0, 0, 90), True, lambda u, w=w, s0=s0, v=v, hh=hh: (lambda x: {'t': (np.sin(w) * (0.9 + v * x), Y + hh * x - 0.2 * x * x, -np.cos(w) * (0.9 + v * x)), 'r': (0, -57.3 * w + 200 * x, 120 * x), 's': (u > s0) * (1 - ease((x - 0.4) / 0.6)) + 1e-4})(np.clip((u - s0) / 0.6, 0, 1)))
    add = f.phase('impact', 0.55); treffer(add, 0.72, 31, 0.15, 0.55); r = rnd(33)
    for k in range(je(9, 6)): d = r.normal(size=3); d /= np.linalg.norm(d); add(kristall(r.uniform(0.4, 0.66), 0.06, k + 13, 6, EIS, 0.55, je(5, 2)).hin(d), False, lambda u, k=k: {'s': S1 * feder(u, 0.01 * (k % 3), 0.2) * (1 - ease((u - 0.36) / 0.2)) + 1e-4})
    splitterregen(add, je(24, 11), 1.3, 21, 0.24, 0.7, 0.9, 0.1); funken(add, je(18, 4), 1.45, 25, 0.2); return f


@fx
def eisdornen():
    f = FX('eisdornen', 'Eisdornen', 'FrostColossus', 'Linie', 'Spalte aus aufbrechenden Eisdornen: läuft von 0 entlang -Z bis 1 (area; im Spiel scale = [2.4, 1, 16], die Dornen sind dafür vorgestaucht) und einzelne Dorngruppe mit Bodenreif (impact).'); add = f.phase('area', 1.6); r = rnd(3); KX, KZ = 1 / 2.4, 1 / 16; n = je(26, 14); st = lambda m: m.s(KX, 1, KZ)
    for k in range(n):
        z = (k + 0.4) / n; h = (0.78 + 0.5 * ((k * 0.618) % 1)) * (0.82 + 0.35 * np.sin(np.pi * z)); x = 0.16 * np.sin(k * 2.3); s0 = 0.02 + 0.44 * z; m = kristall(h, 0.19, k + 3, 6, EIS, 0.42, je(6, 2)).r(-14 + 10 * np.sin(k * 1.9), 0, 20 * np.sin(k * 2.7))
        for i in range(je(3, 1)): m = m + kristall(h * r.uniform(0.3, 0.6), 0.095, k * 5 + i, 6, EIS, 0.5, 4).r(24, 120 * i + 47 * k, 0).t(0.17 * np.cos(2.1 * i + k), 0, 0.17 * np.sin(2.1 * i + k))
        add(st(m), False, lambda u, z=z, x=x, h=h, s0=s0: {'t': (x, -1.25 * h * (1 - min(1.07, feder(u, s0, s0 + 0.11))) - 1.3 * h * ease((u - 0.74 - 0.1 * z) / 0.15), -z), 's': S1 * (u >= s0 - 0.01) + 1e-4})
    m = je(9, 5)
    for k in range(m):   # Reif und Risse laufen der Spalte voraus
        z = (k + 0.5) / m; s0 = max(0, 0.44 * z - 0.05); add(st(eisblume(je(7, 5), k + 2, 1.15, 0.95, LICHT, 0.05, tiefe=2, paare=je(6, 2), breite=0.022)), True, lambda u, z=z, s0=s0: {'t': (0, -0.05 * ease((u - 0.8) / 0.18), -z), 's': np.array([1, 1, 1]) * out((u - s0) / 0.14) * (u > s0) + 1e-4})
        add(st(scheibe(1.0, LICHT, je(28, 8), je(7, 3), 0.85, 1.4).r(-90, 0, 0).t(0, 0.015, 0)), True, lambda u, z=z, s0=s0: {'t': (0, 0, -z), 's': pop(u, s0, s0 + 0.06, s0 + 0.12, s0 + 0.42) + 1e-4})
        if not LEICHT: add(st(puff(0.5, NEBEL, 0.4, k + 4, 20, 5)), True, lambda u, z=z, s0=s0: {'t': (0, 0.2 + 0.5 * out((u - s0) / 0.4), -z), 's': pop(u, s0 + 0.02, s0 + 0.12, s0 + 0.15, s0 + 0.45) + 1e-4})
    for k in range(je(36, 10)):
        z = r.uniform(0, 1); s0 = 0.03 + 0.44 * z; v = r.uniform(-0.45, 0.45); up = r.uniform(0.7, 1.5); L = r.uniform(0.14, 0.26); add(st(splitter(L, L * 0.18, k).r(r.uniform(-60, 60), r.uniform(0, 360), r.uniform(-60, 60))), False, lambda u, z=z, s0=s0, v=v, up=up: (lambda x: {'t': (v * x, 0.1 + 4 * up * x * (0.8 - x), -z), 'r': (0, 500 * x, 0), 's': (u > s0) * (1 - ease((x - 0.6) / 0.35)) + 1e-4})(np.clip((u - s0) / 0.4, 0, 1)))
    add = f.phase('impact', 0.8); r = rnd(8)
    for k in range(je(9, 7)):
        h = 1.02 if k == 0 else r.uniform(0.35, 0.78); a = k * 2.39996; q = 0.0 if k == 0 else r.uniform(0.09, 0.2); m = kristall(h, 0.145 if k == 0 else 0.085, k + 21, 6, EIS, 0.42, je(7, 2)).r(3 if k == 0 else r.uniform(16, 36), 90 - np.degrees(a), 0); s0 = 0.012 * k
        add(m, False, lambda u, a=a, q=q, h=h, s0=s0: {'t': (np.cos(a) * q, -h * 1.12 * (1 - min(1.06, feder(u, s0, s0 + 0.18))) - h * 1.15 * ease((u - 0.72) / 0.26), np.sin(a) * q), 's': S1 * (1 - 0.4 * ease((u - 0.75) / 0.25))})
    add(eisblume(je(9, 6), 4, 0.8, 0.95, LICHT, 0.05, tiefe=2, paare=je(8, 3), breite=0.02), True, lambda u: {'s': S1 * (0.05 + 0.95 * out(u / 0.22)), 't': (0, -0.05 * ease((u - 0.78) / 0.2), 0)}); stoss(add, welle(0.8, 0.2, LICHT, 0.8, je(84, 28), je(8, 3), 0.02, je(24, 14), 0.09), 0.15, 1.05, 0, 0.46, 0.22, 0.61, 1.2); splitterregen(add, je(12, 6), 0.9, 23, 0.17, 1.5, 1.0, 0.02, 0.85); return f


@fx
def kristallsalve():
    f = FX('kristallsalve', 'Kristallsalve', 'FrostColossus', 'Geschoss', 'Kristallfächer: sechs Eislanzen kreisen, wachsen und richten sich aus, Lichtbögen dazwischen (cast), schlanke Lanze mit Splitterkranz und Doppelspur (flight), Zerspringen (impact).'); add = f.phase('cast', 0.7)
    for k in range(6): m = kristall(0.52, 0.062, k + 2, 6, EIS, 0.5, je(6, 2), True).r(-90, 0, 0); add(m, False, lambda u, k=k: (lambda a: {'t': (np.cos(a) * (0.62 - 0.12 * ease((u - 0.6) / 0.4)), np.sin(a) * (0.62 - 0.12 * ease((u - 0.6) / 0.4)), -0.3 * ease((u - 0.8) / 0.2)), 'r': (70 * (1 - ease((u - 0.25) / 0.4)) * np.sin(a), -70 * (1 - ease((u - 0.25) / 0.4)) * np.cos(a), 360 * u), 's': S1 * feder(u, 0.03 * k, 0.35 + 0.03 * k) * (1 - ease((u - 0.9) / 0.1)) + 1e-4})(k * TAU / 6 + 5.5 * ease(u)))
    add(total([sichel(0.62, 0.12, 56, LICHT if k % 2 else POLAR, 0.9, je(30, 7), je(9, 3), 0, k).r(90, 0, 0).r(0, 0, 60 * k) for k in range(6)]), True, lambda u: {'r': (0, 0, np.degrees(5.5 * ease(u)) - 20), 's': pop(u, 0.08, 0.35, 0.72, 0.98) + 1e-4}); add(puff(0.42, LICHT, 0.8, 4, je(32, 10), je(8, 3)), True, lambda u: {'s': 0.15 + pop(u, 0, 0.6, 0.8, 1.0), 'r': (0, 0, 200 * u)}); add(flocke(0.56, 5, 'held'), True, lambda u: {'r': (0, 0, -260 * u), 's': pop(u, 0.1, 0.5, 0.8, 1.0) + 1e-4})
    r = rnd(5)
    for k in range(je(20, 8)): a = r.uniform(0, TAU); s0 = r.uniform(0, 0.5); add(strahl(0.2, 0.013), True, lambda u, a=a, s0=s0: (lambda x: {'t': (np.cos(a + 2 * x) * (1.1 - 0.95 * ease(x)), np.sin(a + 2 * x) * (1.1 - 0.95 * ease(x)), 0), 'r': (0, 0, np.degrees(a + 2 * x) + 60), 's': pop(x, 0, 0.2, 0.7, 1.0) + 1e-4})(np.clip((u - s0) / 0.4, 0, 1)))
    add = f.phase('flight', 0.5, True); lanze = kristall(0.95, 0.10, 7, 6, EIS, 0.5, je(8, 2), True).r(-90, 0, 0).t(0, 0, 0.35); add(total([lanze] + [kristall(0.26, 0.032, k + 3, 6, EIS, 0.6, je(4, 2)).r(38, 0, 0).t(0, 0.07, 0.25).r(0, 0, 60 * k) for k in range(je(6, 6))]), False, lambda u: {'r': (0, 0, 360 * u)})
    for k in range(2): add(band(1.7, 1.35, 0.07, 0.17, 0.07, POLAR if k else LICHT, 0.8, k * np.pi, je(60, 20), je(9, 3), 0, k).r(90, 0, 0).t(0, 0, -0.05), True, lambda u: {'r': (0, 0, -360 * u)})
    add(zunge(1.4, 0.17, LICHT, 0.5, 6, je(22, 7), je(7, 3), je(3, 2), 0.04, je(0.4, 0)).r(90, 0, 0).t(0, 0, -0.25), True, lambda u: {'r': (0, 0, 360 * u), 's': np.array([1, 1, 1 + 0.1 * np.sin(2 * TAU * u)])})
    for k in range(je(12, 7)): add(splitter(0.09, 0.016, k).r(90, 0, 0) if k % 2 else flocke(0.036, k), k % 2 == 0, lambda u, k=k: (lambda v: {'t': (np.cos(k * 2.4 + 5 * v) * (0.09 + 0.12 * v), np.sin(k * 2.4 + 5 * v) * (0.09 + 0.12 * v), 0.2 + 1.2 * v), 's': pfad(v, 0.2) * (1.4 - v), 'r': (0, 0, 360 * v)})(lauf(u, k * 0.618)))
    add = f.phase('impact', 0.5); treffer(add, 0.58, 41, 0.13, 0.5); r = rnd(27)
    for k in range(je(10, 7)): d = r.normal(size=3); d /= np.linalg.norm(d); add(kristall(r.uniform(0.28, 0.5), 0.045, k + 41, 6, EIS, 0.6, je(5, 2)).hin(d), False, lambda u, k=k: {'s': S1 * feder(u, 0.01 * (k % 4), 0.2) * (1 - ease((u - 0.36) / 0.2)) + 1e-4})
    splitterregen(add, je(20, 11), 1.1, 27, 0.2, 0.7, 0.9, 0.08); funken(add, je(14, 3), 1.2, 29, 0.15); return f


@fx
def frostatem():
    f = FX('frostatem', 'Frostatem', 'FrostColossus', 'Kegel', 'Atem des Kolosses: Kälte wird eingesogen (cast), dann ein brausender Strom aus verdrehten Windbahnen, Eislanzen, Flocken und Reifwolken entlang -Z, Länge 1, halber Öffnungswinkel etwa 24 Grad (area, Schleife).'); laden(f, 0.9, 0.3, 51, je(38, 10), True, 1.4)
    add = f.phase('area', 0.8, True); atemkegel(add, 0.45, LICHT, je(11, 7), 3, je(0.42, 0.85), 1.3, 1, 0.03); atemkegel(add, 0.33, POLAR, je(8, 5), 7, je(0.5, 0.95), -1.2, -1, 0.04)
    if not LEICHT: atemkegel(add, 0.16, WEISS, 5, 12, 0.5, 2.0, 1, 0.02)
    for k in range(je(3, 2)): add(welle(0.45, 0.12, LICHT, 0.6, je(84, 14), je(7, 3), 0, je(24, 0), 0.04, 0.03, k).r(-90, 0, 0), True, lambda u, k=k: (lambda v: {'t': (0, 0, -0.97 * v), 's': np.array([v, v, 1]) * pfad(v, 0.15) + 1e-4, 'r': (0, 0, 360 * v)})(lauf(u, k / je(3, 2))))
    for k in range(je(14, 4)): add(wolke(0.17, NEBEL, je(0.20, 0.42), k + 5), True, lambda u, k=k: (lambda v: {'t': (np.cos(k * 2.4) * 0.30 * v, np.sin(k * 2.4) * 0.30 * v, -0.98 * v), 's': (0.25 + 1.6 * v) * pfad(v, 0.2), 'r': (0, 0, 180 * v)})(lauf(u, k * 0.618)))
    flockenstrom(add, je(46, 15), 0.40, 31, 0.024, 1, 8, 2)
    for k in range(je(8, 3)): add(kristall(0.17, 0.016, k + 6, 6, EIS, 0.6, je(4, 2), True).r(-90, 0, 0), False, lambda u, k=k: (lambda v: {'t': (np.cos(k * 2.4 + 1) * 0.26 * v, np.sin(k * 2.4 + 1) * 0.26 * v, -v), 's': pfad(v, 0.15) * (0.6 + 0.7 * v), 'r': (0, 0, 360 * v)})(lauf(u, k * 0.618 + 0.3)))
    return f


@fx
def eissturm():
    f = FX('eissturm', 'Eissturm', 'FrostColossus', 'Fläche', 'Kreisender Schneesturm (Radius 1, Höhe 2,4; im Spiel scale = [r, 1,6, r], Flocken und Kristalle sind dafür vorgestaucht): gegenläufige Windbahnen, Flocken, Eislanzen, wandernde Eisblumen am Boden (area, Schleife).'); add = f.phase('area', 2.0, True); q = 0.27; st = lambda m: m.s(q, 1, q)
    n = je(6, 3); add(total([band(0.62, 0.9, 0.98, 0.84, 0.22, LICHT, 0.27, k * TAU / n, je(60, 14), je(9, 3), 0.1 + 0.2 * (k % 2), k) for k in range(n)]), True, lambda u: {'r': (0, -360 * u, 0)}); n = je(5, 2); add(total([band(0.7, 1.1, 0.80, 0.62, 0.26, POLAR, 0.26, k * TAU / n + 0.4, je(60, 13), je(9, 3), 0.9 + 0.2 * (k % 2), k + 9) for k in range(n)]), True, lambda u: {'r': (0, -360 * u, 0), 't': (0, 0.05 * np.sin(TAU * u), 0)})
    if not LEICHT: add(total([band(0.5, 0.7, 0.92, 0.95, 0.07, WEISS, 0.55, k * TAU / 7, 48, 7, 0.2 + 0.24 * k, k + 20) for k in range(7)]), True, lambda u: {'r': (0, -720 * u, 0)})
    add(boden(1.0, NEBEL, 0.22, 0.015, n=je(56, 16)), True); add(eisblume(je(13, 7), 6, 0.98, 0.6, LICHT, 0.30, breite=0.012, tiefe=2), True, lambda u: {'r': (0, 0, 0), 's': S1 * (1 + 0.012 * np.sin(TAU * u))}); add(welle(1.0, 0.08, LICHT, 0.6, je(120, 26), je(6, 3), 0.02, je(48, 0), 0.03), True, lambda u: {'r': (0, -je(30, 0) * u, 0)}); r = rnd(6)
    for k in range(je(58, 13)):   # Flocken: nur Drehung um Y, damit die Stauchung im Spiel aufgeht
        o = (k * 0.618) % 1; R = r.uniform(0.3, 0.98); h = 0.1 + 2.2 * r.uniform(0, 1); g = r.uniform(0.05, 0.10); w = 2 if R < 0.7 else 1; m = st(flocke(g * (0.8 + 0.6 * R), k, 'held' if k < 8 else 'klein').r(r.uniform(20, 70), 0, 0).r(0, r.uniform(0, 360), 0)); add(m, True, lambda u, o=o, R=R, h=h, w=w, k=k: (lambda a: {'t': (np.cos(a) * R, h + 0.13 * np.sin(TAU * (u + o) * 2), np.sin(a) * R), 'r': (0, -360 * w * u + 57 * k, 0)})(TAU * (w * u + o)))
    for k in range(je(18, 6)):
        o = (k * 0.618) % 1; R = 0.55 + 0.4 * r.uniform(0, 1); h = 0.25 + 1.9 * r.uniform(0, 1); L = r.uniform(0.2, 0.42); m = kristall(L, 0.036, k, 6, EIS, 0.55, je(5, 2), True).r(78 + r.uniform(-10, 10), 0, 0); add(st(m), False, lambda u, o=o, R=R, h=h: (lambda a: {'t': (np.cos(a) * R, h + 0.1 * np.sin(TAU * (u + o)), np.sin(a) * R), 'r': (0, -np.degrees(a) + 180, 0)})(TAU * (2 * u + o)))
    return f


# Runen des Kreises: Striche auf einem 1x1-Feld (x, y), nach Art der Frostrunen im Schloss
RUNEN = [[(0, 0, 0, 1), (0, .5, -.35, .95), (0, .5, .35, .95)], [(-.35, 0, .24, .64), (.35, 0, -.24, .64), (-.24, .62, 0, 1), (.24, .62, 0, 1)], [(0, 0, 0, 1), (0, .8, .34, .52), (.34, .54, 0, .24)], [(0, 0, 0, 1), (-.35, .25, .35, .75), (-.35, .75, .35, .25)], [(-.32, .08, -.32, .92), (.32, .08, .32, .92), (-.32, .1, .32, .9), (-.32, .9, .32, .1)], [(.2, 1, -.22, .66), (-.22, .68, .24, .36), (.24, .38, -.2, 0)], [(0, 0, 0, 1), (0, 1, -.34, .68), (0, 1, .34, .68)], [(0, .02, .3, .5), (0, .02, -.3, .5), (.3, .5, 0, .98), (-.3, .5, 0, .98), (0, .3, 0, .7)]]
def rune(k, h=0.14, w=0.011, st=WEISS, a=1.0):
    ms = []
    for x0, y0, x1, y1 in RUNEN[k % len(RUNEN)]:
        p, q = np.array([x0, y0 - 0.5]) * h, np.array([x1, y1 - 0.5]) * h; d = q - p; l = np.hypot(*d); d /= l; n = np.array([-d[1], d[0]]); m = je(6, 2); c = [[p + d * l * i / (m - 1) + n * w * s * (0.55 + 0.45 * np.sin(np.pi * (0.15 + 0.7 * i / (m - 1)))) for s in ((1, 0, -1) if not LEICHT else (1, -1))] for i in range(m)]; V = np.array(c).reshape(-1, 2); nv = 3 if not LEICHT else 2
        ms.append(Netz(np.stack([V[:, 0], 0 * V[:, 0], -V[:, 1]], 1), gitter(m, nv), ramp(np.tile([0.9, 0.0, 0.9] if nv == 3 else [0.2, 0.2], m), st), a))
    return total(ms)


@fx
def zapfenregen():
    f = FX('zapfenregen', 'Zapfenregen', 'FrostColossus', 'Fläche', 'Eiszapfenregen: warmroter Warnkreis mit Pfeilkranz, zusammenziehenden Wellen und schwebenden Zapfen (area, Radius 1, Schleife), fallender Riesenzapfen mit Reifschweif (flight: Spitze bei 0 nach -Z) und Zersplittern in Kristallkrone und Krater (impact).'); add = f.phase('area', 1.2, True)
    add(welle(1.0, 0.12, WARN, 0.85, je(128, 44), je(7, 3), 0.03, 0, 0, 0.0), True); add(Netz(*(lambda m: (m.V, m.F, m.C, 1.0))(drehkoerper([(0.968, 0.012, 0.35), (0.988, 0.034, 0.78), (1.006, 0.012, 0.35)], je(120, 40), WARNK))), False); add(boden(1.0, LICHT, 0.35, 0.02, n=je(48, 14), noise=0.0), True, lambda u: {'s': S1 * (0.93 + 0.05 * np.sin(TAU * u))})
    add(total([zunge(0.17, 0.05, WARN, 0.95, 5, je(9, 4), je(5, 3), 1, 0).r(90, 0, 0).t(0, 0.03, -0.95).r(0, k * 30, 0) for k in range(12)]), True, lambda u: {'r': (0, 30 * u, 0), 's': S1 * (1 - 0.03 * (0.5 + 0.5 * np.sin(2 * TAU * u)))})
    for k in range(2): add(welle(1.0, 0.13, WARN, 0.85, je(110, 36), je(8, 3), 0.025, je(24, 18), -0.06, 0.0), True, lambda u, k=k: (lambda v: {'s': np.array([1, 1, 1]) * (1.0 - 0.94 * v) * (0.02 < v < 0.985) + 1e-4, 'r': (0, 60 * v, 0)})(lauf(u, k / 2)))
    add(eisblume(6, 3, 0.52, 0.85, LICHT, 0.03, tiefe=2, paare=je(8, 3), breite=0.024, y=0.03), True, lambda u: {'s': S1 * (1 + 0.07 * np.sin(TAU * u)), 'r': (0, 14 * np.sin(TAU * u), 0)}); rn = lambda h, w: total([rune(k, h, w).t(0, 0.035, -0.80).r(0, k * 60, 0) for k in range(6)]); m = rn(0.145, 0.021); add(Netz(m.V - np.array([0, 0.012, 0]), m.F, hexc('#d8441f')), False, fnr := lambda u: {'r': (0, -13 * np.sin(TAU * u), 0)}); add(rn(0.13, 0.010), True, fnr)
    n = je(12, 6)   # schwebende Zapfen über dem Ring zeigen, was gleich fällt (im Spiel scale = [r, 1, r] mit r um 2,2: dafür vorgestaucht)
    for k in range(n): a = k / n * TAU; L = 0.34 + 0.16 * ((k * 0.618) % 1); add(zapfen(L, 0.062, k + 3, EIS, 2).s(0.46, 1, 0.46), False, lambda u, a=a, k=k: {'t': (np.cos(a) * 0.9, 0.30 + 0.05 * np.sin(TAU * (u + k * 0.382)), np.sin(a) * 0.9), 'r': (0, 360 * u, 0)})
    add = f.phase('flight', 0.4, True); g = rnd(12); m = [zapfen(1.66, 0.19, 5)]
    for k in range(je(9, 5)): L = g.uniform(0.35, 1.05); w = k * 2.4; q = 0.15 + 0.07 * (k % 2); m.append(zapfen(L, 0.045 + 0.035 * L, k + 2, EIS, 2).r(-5, 0, 0).r(0, 90 - np.degrees(w), 0).t(np.cos(w) * q, 1.62 - L, np.sin(w) * q))
    m.append(eisblock(0.31, 9, 18, je(3, 1), 0.10).s(1, 0.5, 1).t(0, 1.66, 0)); m += [kristall(0.3, 0.05, k + 6, 6, EIS, 0.5, je(5, 2)).r(38, 72 * k, 0).t(0, 1.68, 0) for k in range(je(5, 3))]; add(total(m).r(90, 0, 0), False, lambda u: {'r': (0, 0, 360 * u)})
    for k in range(je(3, 1)): add(band(1.3, 2.3, 0.10, 0.42, 0.09, POLAR if k % 2 else LICHT, 0.7, k * 2.09, je(60, 14), je(9, 3), 0, k).r(90, 0, 0).t(0, 0, 0.5), True, lambda u: {'r': (0, 0, -360 * u)})
    for k in range(je(8, 3)): add(zunge(2.0 - 0.3 * (k % 3), 0.22, NEBEL if k % 3 == 0 else LICHT, 0.34, k + 15, je(22, 6), je(7, 3), 2, 0.06, je(0.55, 0)).r(90, 0, 0).t(0.2 * np.cos(k * 0.785), 0.2 * np.sin(k * 0.785), 1.35), True, lambda u, k=k: {'r': (0, 0, 360 * u * (1 if k % 2 else -1)), 's': np.array([1, 1, 1 + 0.06 * np.sin(2 * TAU * u + k)])})
    for k in range(je(18, 8)): add(flocke(0.05, k) if k % 2 else splitter(0.14, 0.022, k).r(90, 0, 0), k % 2 == 1, lambda u, k=k: (lambda v: {'t': (np.cos(k * 2.4) * (0.24 + 0.16 * v), np.sin(k * 2.4) * (0.24 + 0.16 * v), 0.5 + 2.6 * v), 's': pfad(v, 0.15) * (1.4 - v), 'r': (0, 0, 360 * v)})(lauf(u, k * 0.618)))
    add = f.phase('impact', 0.7); treffer(add, 0.72, 61, 0.1, 0.45, 0.6, False); add(eisblume(je(12, 7), 7, 1.0, 0.95, LICHT, 0.05, tiefe=2, breite=0.02), True, lambda u: {'s': S1 * (0.05 + 0.95 * out(u / 0.22)), 't': (0, -0.05 * ease((u - 0.76) / 0.22), 0)}); stoss(add, welle(1.0, 0.28, LICHT, 0.95, je(128, 40), je(9, 4), 0.03, je(34, 20), 0.12, 0.07), 0.12, 1.07, 0, 0.48, 0.24, 0.66, 1.2)
    dornenkranz(add, je(11, 9), 0.36, 9, 0.28, 0.55, 0.062, 0.0, 0.04, 0.6, 30, EIS, 0.08); splitterregen(add, je(30, 14), 1.35, 31, 0.24, 1.0, 1.0, 0.0, 0.95); funken(add, je(18, 3), 1.4, 35, 0.17, 1.2)
    for k in range(je(9, 4)): a = k * 2.4; add(eisblock(0.05 + 0.03 * (k % 3), k + 70, 12, je(2, 1)), False, lambda u, a=a, k=k: (lambda x: {'t': (np.cos(a) * (0.5 + 0.08 * k) * out(x), max(0.03, 4 * 0.45 * x * (0.8 - x)), np.sin(a) * (0.5 + 0.08 * k) * out(x)), 'r': (400 * out(x), 250 * out(x), 0), 's': 1 - ease((u - 0.74) / 0.24) + 1e-4})(np.clip(u / 0.7, 0, 1)))
    return f


@fx
def bannkreis():
    f = FX('bannkreis', 'Bannkreis', 'alle', 'Warnung', 'Allgemeiner Warnkreis (Radius 1): warmroter Ring mit zwölf Runen, großer Schneeflockenstern, Wellen, die sich zusammenziehen, und Funkenkranz (area, Schleife; die Ansagezeit als life).'); add = f.phase('area', 1.0, True)
    add(drehkoerper([(0.966, 0.012, 0.3), (0.988, 0.036, 0.72), (1.006, 0.012, 0.25)], je(128, 44), WARNK), False); add(welle(1.0, 0.13, WARN, 0.85, je(128, 44), je(8, 3), 0.02, 0, 0, 0.0), True); add(welle(0.74, 0.022, LICHT, 0.95, je(96, 32), je(5, 3), 0.025, 0, 0, 0.0), True); add(boden(1.0, LICHT, 0.24, 0.012, n=je(56, 16), noise=0.0), True, lambda u: {'s': S1 * (0.95 + 0.04 * np.sin(TAU * u))})
    n = je(12, 8); unter = lambda m, dy: Netz(m.V + np.array([0, dy, 0]), m.F, ramp(0.5 * m.C[:, 0], [(0, '#123a86'), (0.5, '#2a72c8')] if dy == 0 else [(0, '#a5240f'), (0.5, '#ee5a28')]), 1.0); add(unter(total([rune(k, 0.165, 0.021).t(0, 0.035, -0.855).r(0, k * 360 / n, 0) for k in range(n)]), -0.012), False, lambda u: {'r': (0, 11 * np.sin(TAU * u), 0)}); add(total([rune(k, 0.15, 0.011).t(0, 0.035, -0.855).r(0, k * 360 / n, 0) for k in range(n)]), True, lambda u: {'r': (0, 11 * np.sin(TAU * u), 0)})
    st = flocke(0.70, 5, 'held', 0.95).r(-90, 0, 0).t(0, 0.03, 0); fn = lambda u: {'r': (0, -60 * u, 0), 's': S1 * (1 + 0.04 * np.sin(TAU * u))}; dick = flocke(0.715, 5, 'held', 1.0, w=0.052).r(-90, 0, 0).t(0, 0.02, 0); dick.V[:, 1] = 0.02; add(unter(dick, 0), False, fn); add(st, True, fn)
    for k in range(je(3, 2)): add(welle(1.0, 0.13, WARN, 0.9, je(110, 22), je(8, 3), 0.022, je(36, 11), -0.05, 0.0, k), True, lambda u, k=k: (lambda v: {'s': S1 * (1.0 - 0.92 * v) * (0.02 < v < 0.98) + 1e-4, 'r': (0, 40 * v, 0)})(lauf(u, k / je(3, 2))))
    if not LEICHT: add(vorhang(0.99, 0.16, WARN, 0.5, 144, 7, 4, 0.02, 12), True, lambda u: {'r': (0, 30 * u, 0), 's': np.array([1, 1 + 0.25 * np.sin(TAU * u), 1])})
    for k in range(je(24, 0)): a = k / 24 * TAU; add(strahl(0.14, 0.007), True, lambda u, a=a, k=k: (lambda v: {'t': (np.cos(a + 0.26 * v) * 0.99, 0.02 + 0.24 * v, np.sin(a + 0.26 * v) * 0.99), 's': pfad(v, 0.25)})(lauf(u, k * 0.618)))
    return f


@fx
def phasensturm():
    f = FX('phasensturm', 'Phasensturm', 'FrostColossus', 'Fläche', 'Phasenwechsel: Lichtsäule (Höhe 4) mit Windschrauben und Runenring, dann große Frostnova: gezackte Wellen, Polarlicht-Vorhang, Lanzenkranz schießt hinaus, Eisblumen über die ganze Fläche (area, Radius 1, einmalig).'); add = f.phase('area', 1.8)
    saeule = lambda r, a, st: Netz(*(lambda m: (m.V, m.F, m.C, m.A * (1 - np.clip(m.V[:, 1] / 4, 0, 1)) ** 0.8 * (0.62 + 0.38 * np.sin(np.arctan2(m.V[:, 2], m.V[:, 0]) * 9 + m.V[:, 1] * 2))))(drehkoerper([(r * (1 + 0.35 * np.sin(3 * t) * (1 - t)), 4 * t, 0.9 - 0.5 * t) for t in np.linspace(0, 1, je(16, 5))], je(40, 12), st, a=a)))
    add(saeule(0.2, 0.42, [(0, '#5a6cf0'), (0.5, '#6fdcff'), (1, '#f4feff')]), True, lambda u: {'s': np.array([1, 1, 1]) * np.array([pop(u, 0, 0.14, 0.5, 0.95) + 1e-4, out(u / 0.12) + 1e-4, pop(u, 0, 0.14, 0.5, 0.95) + 1e-4]), 'r': (0, 200 * u, 0)}); add(saeule(0.10, 0.5, WEISS), True, lambda u: {'s': np.array([pop(u, 0, 0.1, 0.42, 0.85) + 1e-4, out(u / 0.1) + 1e-4, pop(u, 0, 0.1, 0.42, 0.85) + 1e-4]), 'r': (0, -300 * u, 0)})
    for k in range(je(6, 4)): add(band(1.5, 2.9, 0.42, 0.16, 0.14, POLAR if k % 2 else LICHT, 0.62, k * TAU / je(6, 4), je(72, 16), je(9, 3), 0.0, k), True, lambda u, k=k: {'r': (0, -520 * u, 0), 't': (0, 0.9 * u, 0), 's': np.array([1, 1, 1]) * pop(u, 0.02 * k, 0.2 + 0.02 * k, 0.5, 0.95) + 1e-4})
    for k in range(3):
        def fn(u, k=k): x = np.clip((u - 0.13 - 0.13 * k) / 0.5, 0, 1); return {'s': np.array([1, 1.4 * (1 - ease((x - 0.3) / 0.7)), 1]) * (0.05 + 0.97 * out(x)) * (0 < x < 0.995) + 1e-4, 'r': (0, 25 * x, 0)}
        stoss(add, welle(1.0, 0.26, LICHT, 0.95, je(150, 42), je(9, 3), 0.03, je(44, 21), 0.09, 0.06, k), 0.05, 1.02, 0.13 + 0.13 * k, 0.68 + 0.13 * k, 0.4 + 0.13 * k, 0.7 + 0.13 * k, 1.3, 25)
        if k < je(3, 2): add(vorhang(1.0, 0.42 - 0.08 * k, POLAR, 0.6, je(150, 34), je(9, 3), k + 2, 0.08, 13), True, fn)
    n = je(30, 18)
    for k in range(n):
        a = (k + 0.3 * (k % 3)) / n * TAU; L = 0.32 + 0.2 * ((k * 0.618) % 1); s0 = 0.12 + 0.05 * ((k * 0.382) % 1); add(kristall(L, 0.036, k + 3, 6, EIS, 0.55, je(6, 2), True).r(80, 90 - np.degrees(a), 0), False, lambda u, a=a, s0=s0: (lambda x: {'t': (np.cos(a) * 0.86 * out(x), 0.10 + 0.2 * np.sin(np.pi * min(1, x * 1.15)) - 0.08 * ease((x - 0.75) / 0.25), np.sin(a) * 0.86 * out(x)), 's': pop(x, 0, 0.08, 0.74, 1.0) + 1e-4})(np.clip((u - s0) / 0.72, 0, 1)))
    add(eisblume(je(18, 9), 11, 1.0, 0.85, LICHT, 0.08, breite=0.013), True, lambda u: {'s': S1 * (0.05 + 0.95 * out((u - 0.1) / 0.45)), 't': (0, -0.05 * ease((u - 0.8) / 0.2), 0)}); add(boden(1.0, POLAR, 0.45, 0.012, n=je(56, 14)), True, lambda u: {'s': pop(u, 0.05, 0.3, 0.5, 1.0) + 1e-4})
    if not LEICHT: add(total([rune(k, 0.13, 0.011).t(0, 0.04, -0.42).r(0, k * 40, 0) for k in range(9)]), True, lambda u: {'r': (0, 160 * u, 0), 's': S1 * pop(u, 0.02, 0.15, 0.55, 0.9) + 1e-4})
    flockentanz(add, je(34, 6), 1.0, 13, 0.034, 0.9, 0.14, je(8, 0), 1.4); return f


@fx
def sprungschlag():
    f = FX('sprungschlag', 'Sprungschlag', 'FrostColossus', 'Einschlag', 'Landung des Kolosses: Schollen kippen aus dem Boden, Krater mit Rissen, Dornenkranz, Schockwellen, Brocken und Schneewolke (impact, Durchmesser etwa 2,7).'); add = f.phase('impact', 1.2); r = rnd(7); n = je(14, 8)
    for k in range(n):
        a = (k + r.uniform(-0.2, 0.2)) / n * TAU; R = 0.62 + 0.24 * (k % 2); q = r.uniform(0.2, 0.28); m = eisblock(q, k + 11, 15, je(3, 1), 0.035 if k % 3 == 0 else 0); m = m.s(1.25, 0.42, 0.85); auf = r.uniform(26, 48); s0 = 0.03 * R
        m = m.t(0, 0, 0).r(0, 90 - np.degrees(a), 0); ax = np.array([-np.sin(a), 0, np.cos(a)])
        add(m, False, lambda u, a=a, R=R, auf=auf, s0=s0: (lambda x, z: {'t': (np.cos(a) * (R + 0.10 * x), -0.12 + 0.22 * x - 0.32 * z, np.sin(a) * (R + 0.10 * x)), 'r': (auf * x * np.sin(a), 0, -auf * x * np.cos(a)), 's': S1 * (0.6 + 0.4 * min(1, x)) * (1 - 0.6 * z)})(feder(u, s0, s0 + 0.2), ease((u - 0.76) / 0.22)))
    stoss(add, welle(1.32, 0.36, LICHT, 0.95, je(150, 40), je(9, 3), 0.03, je(44, 20), 0.12, 0.09), 0.08, 1.03, 0, 0.46, 0.22, 0.6, 1.2)
    if not LEICHT: add(vorhang(1.3, 0.34, POLAR, 0.55, 144, 8, 3, 0.12, 13), True, lambda u: {'s': np.array([1, 1.5 * (1 - ease((u - 0.14) / 0.48)), 1]) * (0.08 + 0.94 * out((u - 0.03) / 0.45)) * (u < 0.62) + 1e-4}); stoss(add, welle(1.1, 0.2, POLAR, 0.7, 120, 7, 0.03, 30, 0.08), 0.08, 1.13, 0.08, 0.6, 0.32, 0.66)
    add(eisblume(je(15, 8), 13, 1.3, 0.95, LICHT, 0.05, tiefe=je(3, 2), breite=0.016), True, lambda u: {'s': S1 * (0.05 + 0.95 * out(u / 0.24)), 't': (0, -0.06 * ease((u - 0.8) / 0.18), 0)}); add(boden(1.15, LICHT, 0.5, 0.012, n=je(48, 14)), True, lambda u: {'s': pop(u, 0, 0.1, 0.45, 1.0) + 1e-4}); dornenkranz(add, je(15, 7), 1.08, 15, 0.26, 0.5, 0.055, 0.03, 0.07, 0.74, 26)
    for k in range(je(16, 3)): a = r.uniform(0, TAU); v = r.uniform(0.6, 1.35); up = r.uniform(0.6, 1.15); q = r.uniform(0.04, 0.09); add(eisblock(q, k + 40, 12, je(2, 0)), False, lambda u, a=a, v=v, up=up, q=q: (lambda x: {'t': (np.cos(a) * v * x, max(q * 0.5, 4 * up * x * (0.88 - x)), np.sin(a) * v * x), 'r': (500 * x, 260 * x, 0), 's': 1 - ease((u - 0.76) / 0.22) + 1e-4})(np.clip(u / 0.62, 0, 1)))
    reifnebel(add, je(13, 4), 1.05, 70, 0.40, 0.45, 0.19, [(0, '#a9cfe8'), (0.5, '#6d9fc8'), (1, '#36669e')], 0.0, 0.14); splitterregen(add, je(24, 7), 1.5, 37, 0.2, 1.2, 1.0, 0.0, 0.8); flockentanz(add, je(20, 0), 1.3, 41, 0.05, 0.8, 0.0, 5); return f


if __name__ == '__main__':
    ziel = sys.argv[1]; wahl = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None; summe = [0, 0]
    for fn in ALL:
        if wahl and fn.__name__ not in wahl: continue
        d = os.path.join(ziel, fn.__name__); os.makedirs(d, exist_ok=True); z = f'{fn.__name__:14s}'
        for i, q in enumerate((False, True)): K.setze(q); globals()['LEICHT'] = q; e = fn(); name = e.id + ('_mobil' if q else ''); size, info = e.write(f'{d}/{name}.glb', f'{d}/{name}.json', 20 if q else 30); summe[i] += size; z += f" {'mobil' if q else 'pc'} {size // 1024:4d} KB " + ' '.join(f"{k}={v['triangles']}" for k, v in info.items()) + ' |'
        print(z, flush=True)
    print('Summe KB', summe[0] // 1024, summe[1] // 1024)
