"""Angriffseffekte der Eisebene (RuneFX-Format)."""
import numpy as np
from common import *
from fx import FX, ease, out, pop

ALL = []
def fx(fn):
    ALL.append(fn); return fn

ICE, ICE2, GLW, GLW2, WHT, DEEP = '#a9dcf5', '#e2f6ff', '#6fe0ff', '#bff4ff', '#ffffff', '#3f86c8'


def shard(L=0.4, r=0.06, col=ICE2, n=4):
    return lathe([(0, -L * 0.25), (r, 0), (r * 0.6, L * 0.55), (0, L)], n, col)


def burst(ph, n=10, R=1.0, seed=1, L=0.35, col=ICE2, start=0.0, end=0.8, up=0.5, glow=False):
    rng = np.random.default_rng(seed)
    for i in range(n):
        d = rng.normal(size=3); d[1] = abs(d[1]) * up + 0.2; d /= np.linalg.norm(d)
        yaw = np.degrees(np.arctan2(d[0], d[2])); pitch = np.degrees(np.arccos(np.clip(d[1], -1, 1)))
        sp = rng.uniform(0.6, 1.0) * R; rot = rng.uniform(0, 360)
        m = shard(L * rng.uniform(0.6, 1.2), L * 0.16, col).r(pitch, 0, 0).r(0, yaw, 0)
        ph.add(m, glow, lambda u, d=d, sp=sp, rot=rot: {'t': d * sp * out((u - start) / (end - start)) - np.array([0, 0.6, 0]) * ((u - start) / (end - start)) ** 2 * sp,
                                                          'r': (rot * u, rot * u * 0.5, 0), 's': 1 - ease((u - end * 0.7) / (end * 0.3 + 0.2))})


def glow_sphere(ph, r=1.0, col=GLW, a=0.7, t0=0.0, t1=0.25, t2=0.5, smax=1.37):
    ph.add(ico(r, 1, col), True, lambda u: {'s': smax * out(u / t1) if u < t1 else smax * (1 - ease((u - t1) / (t2 - t1))) + 1e-3}, a, 0.9)


def ring(ph, r=1.0, w=0.08, col=GLW, glow=True, t0=0.0, t1=0.6, s0=0.2, s1=1.0, y=0.03, a=0.9, n=24):
    m = torus(1.0, w, n, 3, col).s(1, 0.25, 1).t(0, y, 0)
    ph.add(m, glow, lambda u: {'s': (s0 + (s1 - s0) * out((u - t0) / (t1 - t0))) * r * np.array([1, 1, 1]) if u >= t0 else 1e-3,
                               't': (0, 0, 0)} if u >= t0 else {'s': 1e-3}, a)


def cast_flare(f, col=GLW, dur=0.45):
    ph = f.phase('cast', dur)
    ph.add(ico(0.12, 1, WHT), False, lambda u: {'s': pop(u, 0, 0.3, 0.7, 1.0) + 1e-3})
    ph.add(ico(0.23, 1, col), True, lambda u: {'s': 0.4 + 0.8 * pop(u, 0, 0.4, 0.6, 1.0)}, 0.8, 0.8)
    for k in range(6):
        ph.add(shard(0.18, 0.025, ICE2).r(90, 0, 0).t(0, 0, -0.1).r(0, 0, k * 60).fn(lambda V: V), False,
               lambda u, k=k: {'r': (0, 0, k * 60 + 200 * u), 's': pop(u, 0.1, 0.4, 0.6, 1.0) + 1e-3, 't': (np.sin(np.radians(k * 60)) * 0.14 * (1 - u), np.cos(np.radians(k * 60)) * 0.14 * (1 - u), 0)})
    return ph


# ====================================================================== Frostwolf
@fx
def wolfsbiss():
    f = FX('wolfsbiss', 'Frostbiss', 'FrostWolf', 'Nahkampf', 'Biss des Frostwolfs: zwei Eis-Sicheln schnappen zu, Splitter fliegen. Abspielen am Treffpunkt vor dem Maul.')
    ph = f.phase('impact', 0.5)
    for sy in (1, -1):
        arc = torus(0.45, 0.05, 14, 3, ICE2, arc=150).r(0, 0, 0).r(90, 0, 0)
        for k in range(5): arc = arc + cone(0.04, 0.16, 3, WHT).r(0, 0, 0).t(0.45 * np.cos(np.radians(15 + k * 30)), -0.0, 0.45 * np.sin(np.radians(15 + k * 30))).r(90 if sy > 0 else -90, 0, 0)
        ph.add(arc.r(0, 0, 90 * sy).r(0, 0, 0), False, lambda u, sy=sy: {'t': (0, sy * 0.35 * (1 - out(u / 0.35)), 0), 'r': (0, -75, 0), 's': (1 - ease((u - 0.6) / 0.4)) + 1e-3})
    glow_sphere(ph, 0.6, GLW, 0.6, t1=0.2, t2=0.5, smax=1.0)
    burst(ph, 8, 0.9, 3, 0.25)
    return f


@fx
def frostgeheul():
    f = FX('frostgeheul', 'Frostgeheul', 'FrostWolf', 'Ruf', 'Heulen des Frostwolfs: Kälteringe wandern nach außen (Radius 1, im Spiel skalieren). Für Clip Howl.')
    ph = f.phase('area', 1.6, loop=False)
    for k in range(3):
        ring(ph, 1.0, 0.05, GLW, True, t0=k * 0.18, t1=k * 0.18 + 0.55, s0=0.1, s1=1.0, y=0.05 + k * 0.15, a=0.75)
    for k in range(10):
        a_ = k * 36
        ph.add(ico(0.05, 0, WHT).t(0, 0.2, 0), True, lambda u, a_=a_: {'t': (np.sin(np.radians(a_)) * out(u), 0.4 * u, np.cos(np.radians(a_)) * out(u)), 's': 1 - u + 1e-3}, 0.9)
    return f


# ====================================================================== Frostritter
@fx
def eisklinge():
    f = FX('eisklinge', 'Eisklinge', 'FrostKnight', 'Nahkampf', 'Schwerthiebe des Frostritters: senkrechte Sichel (cast, Clip Attack), waagerechter Rundhieb (area, Clip Sweep), Eissplitter beim Treffer (impact).')
    ph = f.phase('cast', 0.45)
    sw = torus(1.3, 0.06, 18, 3, GLW2, arc=170).r(0, 0, 0)
    sw.V[:, 1] *= 0.15
    ph.add(sw.r(0, 0, 90).r(0, 90, 0), True, lambda u: {'r': (-120 * out(u / 0.6) + 60, 0, 0), 's': (1 - ease((u - 0.5) / 0.5)) + 1e-3, 't': (0, 0, 0)}, 0.85, 0.2)
    ph.add(torus(1.25, 0.025, 18, 3, WHT, arc=150).r(0, 0, 90).r(0, 90, 0), False, lambda u: {'r': (-120 * out(u / 0.6) + 60, 0, 0), 's': (1 - ease((u - 0.35) / 0.3)) + 1e-3})
    ph = f.phase('area', 0.55, loop=False)
    m = torus(1.0, 0.05, 24, 3, GLW2, arc=300)
    m.V[:, 1] *= 0.2
    ph.add(m.t(0, 1.0, 0), True, lambda u: {'r': (0, 200 * out(u), 0), 's': (0.6 + 0.4 * out(u)) * (1 - ease((u - 0.6) / 0.4)) + 1e-3}, 0.85, 0.1)
    for k in range(10):
        ph.add(shard(0.2, 0.03, ICE2).r(0, 0, 90).t(0, 1.0, 1.0).r(0, k * 30, 0), False, lambda u, k=k: {'r': (0, 200 * out(u), 0), 's': pop(u, k * 0.04, k * 0.04 + 0.1, 0.6, 1.0) + 1e-3})
    ph = f.phase('impact', 0.5)
    glow_sphere(ph, 0.5, GLW, 0.7, t1=0.15, t2=0.45, smax=1.0)
    burst(ph, 10, 1.0, 5, 0.3)
    return f


# ====================================================================== Schneegeist
@fx
def geisterhauch():
    f = FX('geisterhauch', 'Geisterhauch', 'SnowWraith', 'Kegel', 'Eisiger Atem des Schneegeists: Kegel entlang -Z mit Länge 1 (im Spiel auf die Reichweite skalieren). Für Clip Cast; Klauenhieb als impact.')
    cast_flare(f, GLW, 0.5)
    ph = f.phase('area', 1.0)
    rng = np.random.default_rng(4)
    for k in range(14):
        off = k / 14
        flake = ico(0.06, 0, WHT if k % 3 else ICE2)
        ph.add(flake, k % 2 == 0, lambda u, off=off, k=k: {'t': (np.sin(k * 2.3 + u * 6) * 0.25 * ((u + off) % 1), np.cos(k * 1.7 + u * 6) * 0.2 * ((u + off) % 1), -((u + off) % 1)),
                                                        's': 0.5 + 2.2 * ((u + off) % 1)}, 0.8)
    cone_ = lathe([(0.0, 0), (0.12, 0.2), (0.3, 1.0)], 10, GLW, cap0=False, cap1=False).r(-90, 0, 0)
    ph.add(cone_, True, lambda u: {'r': (0, 0, 360 * u)}, 0.35, 0.6)
    ph = f.phase('impact', 0.45)
    for k in range(3):
        cl = torus(0.35, 0.03, 10, 3, GLW2, arc=120).r(90, 0, 0).t(0, (k - 1) * 0.15, 0)
        ph.add(cl, True, lambda u, k=k: {'r': (0, -60 + 120 * out(u / 0.5), 40), 's': (1 - ease((u - 0.5) / 0.5)) + 1e-3}, 0.9)
    burst(ph, 6, 0.6, 9, 0.2, WHT)
    return f


# ====================================================================== Frostlaterne
@fx
def frostfunke():
    f = FX('frostfunke', 'Frostfunke', 'FrostLantern', 'Geschoss', 'Blaue Irrlichtflamme der Frostlaterne: Aufladen (cast), Flug mit Funkenschweif (flight, Spitze bei 0, Schweif nach +Z), Einschlag (impact).')
    cast_flare(f, GLW, 0.55)
    ph = f.phase('flight', 0.6)
    ph.add(ico(0.12, 1, WHT), False, lambda u: {'s': 1 + 0.15 * np.sin(u * 2 * np.pi * 3)})
    ph.add(ico(0.28, 1, GLW), True, lambda u: {'s': 1 + 0.2 * np.sin(u * 2 * np.pi * 2)}, 0.75, 0.9)
    ph.add(lathe([(0.0, 0), (0.18, 0.1), (0.12, 0.5), (0, 1.1)], 6, GLW2).r(90, 0, 0), True, lambda u: {'r': (0, 0, 720 * u), 's': (1, 1, 1 + 0.2 * np.sin(u * 12.56))}, 0.6, 0.7)
    for k in range(6):
        off = k / 6
        ph.add(ico(0.035, 0, GLW2), True, lambda u, off=off, k=k: {'t': (np.sin(k * 2.1) * 0.15, np.cos(k * 1.3) * 0.15, 1.2 * ((u + off) % 1)), 's': 1 - ((u + off) % 1) + 1e-3}, 0.9)
    ph = f.phase('impact', 0.5)
    glow_sphere(ph, 0.7, GLW, 0.7, t1=0.15, t2=0.5, smax=1.3)
    ring(ph, 1.0, 0.05, GLW2, True, 0.0, 0.4, 0.2, 1.1, 0.0, 0.8)
    burst(ph, 8, 0.8, 11, 0.18, GLW2, glow=True)
    return f


# ====================================================================== Eisskorpion
@fx
def eisstachel():
    f = FX('eisstachel', 'Eisstachel', 'IceScorpion', 'Geschoss', 'Gespuckter Eisdorn des Eisskorpions (flight) und Stich-Einschlag (impact). Clip Attack.')
    ph = f.phase('flight', 0.5)
    ph.add(lathe([(0, 0), (0.07, 0.12), (0.05, 0.5), (0, 0.65)], 5, ICE2).r(90, 0, 0).t(0, 0, -0.1), False, lambda u: {'r': (0, 0, 720 * u)})
    ph.add(lathe([(0, 0), (0.12, 0.15), (0, 0.9)], 6, GLW).r(90, 0, 0), True, lambda u: {'s': (1, 1, 1 + 0.25 * np.sin(u * 12.56))}, 0.55, 0.6)
    ph = f.phase('impact', 0.45)
    glow_sphere(ph, 0.4, GLW, 0.65, t1=0.12, t2=0.4, smax=1.0)
    for k in range(5):
        sp = shard(0.4, 0.05, ICE2).r(0, k * 72, 25)
        ph.add(sp, False, lambda u: {'s': pop(u, 0, 0.15, 0.6, 1.0) + 1e-3})
    return f


# ====================================================================== Frostriese
@fx
def riesenstampf():
    f = FX('riesenstampf', 'Riesenstampf', 'FrostGiant', 'Fläche', 'Stampfen des Frostriesen: Schockwelle mit aufbrechenden Eisdornen (area, Radius 1) und Staub-Einschlag (impact). Clip Stomp.')
    ph = f.phase('area', 1.2, loop=False)
    ring(ph, 1.0, 0.07, GLW, True, 0.0, 0.5, 0.05, 1.0, 0.03, 0.85)
    ph.add(disc(1.0, 20, '#cfe8f8').t(0, 0.02, 0), True, lambda u: {'s': out(u / 0.4) + 1e-3}, 0.35, 0.8)
    for k in range(14):
        a_ = k / 14 * 360; r = 0.75 + 0.2 * (k % 3) / 2
        sp = shard(0.55 + 0.25 * (k % 3), 0.08, ICE if k % 2 else ICE2, 5).r(np.sign(np.sin(k)) * 15, 0, 0).t(np.sin(np.radians(a_)) * r, 0, np.cos(np.radians(a_)) * r)
        ph.add(sp, False, lambda u, k=k: {'t': (0, -0.6 + 0.6 * out((u - 0.05 - k * 0.012) / 0.25), 0), 's': (1 - ease((u - 0.75) / 0.25)) + 1e-3})
    ph = f.phase('impact', 0.7)
    for k in range(8):
        a_ = k * 45
        ph.add(ico(0.3, 1, '#7d96ad'), True, lambda u, a_=a_: {'t': (np.sin(np.radians(a_)) * 0.9 * out(u), 0.15 + 0.3 * u, np.cos(np.radians(a_)) * 0.9 * out(u)), 's': 0.5 + 1.2 * u * (1 - ease((u - 0.6) / 0.4)) + 1e-3}, 0.45, 0.7)
    glow_sphere(ph, 0.6, GLW, 0.5, t1=0.1, t2=0.4, smax=1.2)
    return f


@fx
def eisbrocken():
    f = FX('eisbrocken', 'Eisbrocken', 'FrostGiant', 'Geschoss', 'Geschleuderter Eisbrocken des Frostriesen: wächst in der Hand (cast), taumelt im Flug (flight), zerschellt (impact). Clip Throw.')
    rock_ = rock(0.45, 1, 1.0, 0.25, 5, ICE, 'ice', flat_bottom=False).grad('#6fa8d8', ICE2, lo=-0.4, hi=0.4)
    rock_.snow(0.6, WHT, None, 0.3)
    ph = f.phase('cast', 0.6)
    ph.add(rock_.copy(), False, lambda u: {'s': out(u / 0.8) + 1e-3, 'r': (0, 200 * u, 0)})
    ph.add(ico(0.6, 1, GLW), True, lambda u: {'s': out(u / 0.6) * (1 - 0.4 * u) + 1e-3}, 0.4, 0.9)
    ph = f.phase('flight', 0.8)
    ph.add(rock_.copy(), False, lambda u: {'r': (720 * u, 360 * u, 0)})
    for k in range(5):
        off = k / 5
        ph.add(ico(0.12, 0, WHT), True, lambda u, off=off, k=k: {'t': (np.sin(k * 2.0) * 0.2, np.cos(k * 1.1) * 0.2, 0.3 + 1.2 * ((u + off) % 1)), 's': 1.3 * (1 - ((u + off) % 1)) + 1e-3}, 0.6)
    ph = f.phase('impact', 0.7)
    burst(ph, 12, 1.3, 17, 0.4, ICE)
    for k in range(6):
        ph.add(rock(0.18, 0, 1.0, 0.3, k + 30, ICE, 'ice', False), False, lambda u, k=k: {'t': (np.sin(k * 1.05) * 1.1 * out(u), 0.6 * np.sin(np.pi * min(1, u * 1.3)), np.cos(k * 1.05) * 1.1 * out(u)), 'r': (300 * u, 200 * u, 0), 's': (1 - ease((u - 0.7) / 0.3)) + 1e-3})
    glow_sphere(ph, 0.8, GLW, 0.55, t1=0.12, t2=0.45, smax=1.37)
    return f


# ====================================================================== Frostkoloss (Boss)
@fx
def kolosshieb():
    f = FX('kolosshieb', 'Kolosshieb', 'FrostColossus', 'Nahkampf', 'Weiter Rundschlag des Frostkolosses (area, Radius 1 um den Boss, im Spiel skalieren) mit Treffer-Splittern (impact). Clip Attack.')
    ph = f.phase('area', 0.7, loop=False)
    m = torus(1.0, 0.09, 28, 3, GLW2, arc=200)
    m.V[:, 1] *= 0.25
    ph.add(m.t(0, 0.5, 0), True, lambda u: {'r': (0, -100 + 200 * out(u / 0.6), 0), 's': (1 - ease((u - 0.6) / 0.4)) + 1e-3}, 0.9, 0.1)
    for k in range(12):
        ph.add(shard(0.35, 0.05, ICE2, 5).r(0, 0, -80).t(0, 0.5, 1.0).r(0, k * 16 - 90, 0), False, lambda u, k=k: {'r': (0, -100 + 200 * out(u / 0.6), 0), 's': pop(u, 0.02 * k, 0.02 * k + 0.1, 0.55, 0.9) + 1e-3})
    ph = f.phase('impact', 0.55)
    glow_sphere(ph, 0.7, GLW, 0.7, t1=0.15, t2=0.5, smax=1.37)
    burst(ph, 12, 1.2, 21, 0.4)
    return f


@fx
def eisdornen():
    f = FX('eisdornen', 'Eisdornen', 'FrostColossus', 'Linie', 'Reihe aufbrechender Eisdornen nach dem Bodenstoß: läuft von 0 entlang -Z bis 1 (Länge im Spiel skalieren). Clip Slam; impact = einzelner Dorn.')
    ph = f.phase('area', 1.6, loop=False)
    n = 12
    for k in range(n):
        z = -k / (n - 1)
        h = 0.5 + 0.35 * ((k * 7) % 3) / 2
        sp = shard(h, 0.09, ICE if k % 2 else ICE2, 5).r((k % 2 - 0.5) * 20, 0, (k % 3 - 1) * 12).t(((k * 5) % 3 - 1) * 0.06, 0, z)
        t0 = k / n * 0.45
        ph.add(sp, False, lambda u, t0=t0: {'t': (0, -0.9 + 0.9 * out((u - t0) / 0.12), 0), 's': (1 - ease((u - 0.8) / 0.2)) + 1e-3})
        ph.add(disc(0.18, 8, GLW).t(0, 0.02, z), True, lambda u, t0=t0: {'s': pop(u, t0 - 0.05, t0, t0 + 0.1, t0 + 0.3) * 1.5 + 1e-3}, 0.8, 0.8)
    ph = f.phase('impact', 0.8)
    for k in range(5):
        sp = shard(1.0 - 0.15 * k, 0.16, ICE2 if k == 0 else ICE, 5).r(0 if k == 0 else 25, k * 72, 0)
        ph.add(sp, False, lambda u, k=k: {'t': (0, -1.0 + out(u / 0.2), 0), 's': (1 - ease((u - 0.75) / 0.25)) + 1e-3})
    ring(ph, 0.8, 0.06, GLW, True, 0, 0.3, 0.2, 1.0, 0.02, 0.8)
    return f


@fx
def kristallsalve():
    f = FX('kristallsalve', 'Kristallsalve', 'FrostColossus', 'Geschoss', 'Fächer aus kreisenden Eiskristallen des Frostkolosses: Sammeln (cast), Flug (flight), Einschlag (impact). Clip Volley.')
    ph = f.phase('cast', 0.7)
    for k in range(6):
        ph.add(shard(0.5, 0.08, ICE2, 5).r(90, 0, 0).t(0, 0, 0.6).r(0, k * 60, 0), False, lambda u, k=k: {'r': (0, 540 * u, 0), 's': out(u / 0.4) * (1 - 0.6 * ease((u - 0.6) / 0.4)) + 1e-3})
    ph.add(ico(0.35, 1, GLW), True, lambda u: {'s': 0.5 + pop(u, 0, 0.5, 0.8, 1.0)}, 0.7, 0.8)
    ph = f.phase('flight', 0.5)
    ph.add(lathe([(0, 0), (0.12, 0.2), (0.1, 0.7), (0, 0.95)], 6, ICE2).r(90, 0, 0).t(0, 0, -0.2), False, lambda u: {'r': (0, 0, 1080 * u)})
    ph.add(lathe([(0, 0), (0.22, 0.25), (0, 1.4)], 6, GLW).r(90, 0, 0), True, lambda u: {'r': (0, 0, -360 * u)}, 0.5, 0.7)
    ph = f.phase('impact', 0.5)
    glow_sphere(ph, 0.6, GLW, 0.7, t1=0.12, t2=0.45, smax=1.2)
    burst(ph, 9, 1.0, 27, 0.3)
    return f


@fx
def frostatem():
    f = FX('frostatem', 'Frostatem', 'FrostColossus', 'Kegel', 'Frostatem des Kolosses: Glühen am Mund (cast), Kegel aus Eisnebel und Flocken entlang -Z, Länge 1, Öffnungswinkel etwa 2 × 24 Grad (area). Clip Breath.')
    ph = f.phase('cast', 0.9)
    ph.add(ico(0.3, 1, GLW), True, lambda u: {'s': 0.3 + 1.2 * ease(u)}, 0.8, 0.8)
    for k in range(8):
        a_ = k * 45
        ph.add(ico(0.05, 0, WHT), True, lambda u, a_=a_: {'t': (np.sin(np.radians(a_ + 200 * u)) * 0.8 * (1 - u), np.cos(np.radians(a_ + 200 * u)) * 0.8 * (1 - u), 0), 's': u + 1e-3}, 0.9)
    ph = f.phase('area', 0.8)
    for j in range(3):
        cone_ = lathe([(0.0, 0), (0.15, 0.15), (0.45, 1.0)], 12, GLW if j != 1 else GLW2, cap0=False, cap1=False).r(-90, 0, 0)
        ph.add(cone_, True, lambda u, j=j: {'r': (0, 0, 120 * u * (1 if j % 2 else -1) + j * 40), 's': (1 + 0.05 * j, 1 + 0.05 * j, 1 - 0.1 * j)}, 0.3, 0.5)
    for k in range(18):
        off = k / 18
        ph.add(shard(0.12, 0.03, WHT if k % 3 else ICE2), k % 2 == 0, lambda u, off=off, k=k: {'t': (np.sin(k * 2.3) * 0.38 * ((u + off) % 1), np.cos(k * 1.9) * 0.3 * ((u + off) % 1), -((u + off) % 1)),
                                                                                         'r': (k * 40 + 500 * u, k * 20, 0), 's': 0.5 + 2.0 * ((u + off) % 1)}, 0.9)
    return f


@fx
def eissturm():
    f = FX('eissturm', 'Eissturm', 'FrostColossus', 'Fläche', 'Kreisender Schneesturm um eine Zone (Radius 1, Höhe 2,4), bleibt aktiv. Clip Cast in Phase 2.')
    ph = f.phase('area', 2.0)
    ph.add(disc(1.0, 24, '#cfe8f8').t(0, 0.02, 0), True, lambda u: {'s': 1}, 0.28, 0.6)
    for j in range(3):
        band = lathe([(0.95 - j * 0.15, 0), (0.85 - j * 0.15, 0.8 + j * 0.5)], 14, GLW if j != 1 else GLW2, cap0=False, cap1=False)
        ph.add(band.t(0, j * 0.3, 0), True, lambda u, j=j: {'r': (0, 360 * u * (2 - j % 2 * 3), 0)}, 0.22, 0.2)
    for k in range(28):
        off = k / 28; r = 0.25 + 0.7 * ((k * 37) % 10) / 10; h = 0.1 + 2.2 * ((k * 53) % 10) / 10
        ph.add(shard(0.14, 0.03, WHT if k % 2 else ICE2), k % 3 == 0, lambda u, off=off, r=r, h=h: {'t': (np.sin(2 * np.pi * (u * 2 + off)) * r, h + 0.15 * np.sin(2 * np.pi * (u + off) * 3), np.cos(2 * np.pi * (u * 2 + off)) * r), 'r': (0, 720 * (u + off), 70)}, 0.9)
    return f


@fx
def zapfenregen():
    f = FX('zapfenregen', 'Zapfenregen', 'FrostColossus', 'Fläche', 'Eiszapfenregen: Warnkreis am Boden (area, Radius 1), fallender Zapfen (flight: Spitze bei 0 nach -Z, im Spiel nach unten ausrichten) und Zersplittern (impact).')
    ph = f.phase('area', 1.2)
    ph.add(disc(1.0, 24, '#9fdcff').t(0, 0.03, 0), True, lambda u: {'s': 0.98}, 0.22, 0.0)
    ring(ph, 1.0, 0.05, GLW, True, 0.0, 1.0, 1.0, 1.0, 0.04, 0.8, 28)
    ph.add(torus(1.0, 0.04, 24, 3, GLW2).s(1, 0.25, 1).t(0, 0.05, 0), True, lambda u: {'s': 1.0 - 0.95 * u}, 0.8)
    ph = f.phase('flight', 0.4)
    ph.add(lathe([(0.0, 0), (0.12, 0.35), (0.22, 1.5), (0.0, 1.7)], 6, ICE2).r(90, 0, 0), False, lambda u: {'r': (0, 0, 90 * u)})
    ph.add(lathe([(0.0, 0.3), (0.3, 1.2), (0.0, 3.0)], 6, GLW).r(90, 0, 0), True, lambda u: {}, 0.4, 0.6)
    ph = f.phase('impact', 0.7)
    burst(ph, 14, 1.2, 31, 0.35)
    ring(ph, 1.0, 0.07, GLW, True, 0, 0.35, 0.2, 1.0, 0.02, 0.8)
    glow_sphere(ph, 0.7, GLW, 0.55, t1=0.1, t2=0.45, smax=1.3)
    return f


@fx
def bannkreis():
    f = FX('bannkreis', 'Bannkreis', 'alle', 'Warnung', 'Allgemeiner Warnkreis für Flächenangriffe (Radius 1): pulsiert und zieht sich zusammen. Mit der Ansagezeit als life abspielen.')
    ph = f.phase('area', 1.0)
    ph.add(disc(1.0, 28, '#7fd0ff').t(0, 0.02, 0), True, lambda u: {'s': 1}, 0.18, 0.0)
    ph.add(torus(1.0, 0.035, 28, 3, GLW2).s(1, 0.25, 1).t(0, 0.03, 0), True, lambda u: {'s': 1}, 0.95)
    ph.add(torus(1.0, 0.03, 28, 3, GLW).s(1, 0.25, 1).t(0, 0.03, 0), True, lambda u: {'s': 1 - 0.9 * u}, 0.8)
    for k in range(6):
        ph.add(rune_mark(k).t(0, 0.04, 0.82).r(0, k * 60, 0), True, lambda u, k=k: {'r': (0, 60 * u, 0)}, 0.9)
    return f


def rune_mark(seed):
    m = box(0.04, 0.01, 0.22, '#bff4ff', center_y=True) + box(0.04, 0.01, 0.12, '#bff4ff', center_y=True).r(0, 40 if seed % 2 else -40, 0).t(0.04, 0, 0.03)
    return m


@fx
def phasensturm():
    f = FX('phasensturm', 'Phasensturm', 'FrostColossus', 'Fläche', 'Phasenwechsel des Kolosses: Lichtsäule und große Frostnova (area, Radius 1, einmalig). Clip Roar.')
    ph = f.phase('area', 1.8, loop=False)
    ph.add(lathe([(0.25, 0), (0.18, 4.0)], 10, GLW2, cap0=False, cap1=False), True, lambda u: {'s': (pop(u, 0, 0.15, 0.5, 1.0) + 1e-3, 1, pop(u, 0, 0.15, 0.5, 1.0) + 1e-3)}, 0.7, 0.2)
    for k in range(2):
        ring(ph, 1.0, 0.08, GLW, True, 0.15 + k * 0.2, 0.75 + k * 0.2, 0.05, 1.0, 0.05, 0.9)
    for k in range(16):
        a_ = k / 16 * 360
        ph.add(shard(0.6, 0.07, ICE2, 5).r(70, 0, 0).t(0, 0, 0).r(0, a_, 0), False, lambda u, a_=a_: {'t': (np.sin(np.radians(a_)) * out((u - 0.15) / 0.6), 0.1, np.cos(np.radians(a_)) * out((u - 0.15) / 0.6)), 's': pop(u, 0.15, 0.25, 0.7, 1.0) + 1e-3})
    return f


@fx
def sprungschlag():
    f = FX('sprungschlag', 'Sprungschlag', 'FrostColossus', 'Einschlag', 'Landung nach dem Sprung des Kolosses: Krater aus Eisschollen, Schockring und Schneewolke (impact, Durchmesser etwa 2,7). Clip Leap.')
    ph = f.phase('impact', 1.2)
    for k in range(10):
        a_ = k * 36 + 10
        sl = box(0.5, 0.12, 0.35, ICE2 if k % 2 else ICE).t(0, -0.06, 0)
        ph.add(sl.r(0, a_, 0), False, lambda u, a_=a_: {'t': (np.sin(np.radians(a_)) * 0.8, 0.05, np.cos(np.radians(a_)) * 0.8), 'r': (np.cos(np.radians(a_)) * -35 * out(u / 0.2), 0, np.sin(np.radians(a_)) * 35 * out(u / 0.2)), 's': (1 - ease((u - 0.8) / 0.2)) + 1e-3})
    ring(ph, 1.3, 0.09, GLW, True, 0, 0.35, 0.1, 1.0, 0.03, 0.9)
    for k in range(8):
        a_ = k * 45
        ph.add(ico(0.32, 1, '#7d96ad'), True, lambda u, a_=a_: {'t': (np.sin(np.radians(a_)) * 1.1 * out(u), 0.2 + 0.4 * u, np.cos(np.radians(a_)) * 1.1 * out(u)), 's': 0.4 + 1.3 * u * (1 - ease((u - 0.6) / 0.4)) + 1e-3}, 0.45, 0.7)
    glow_sphere(ph, 0.9, GLW, 0.5, t1=0.08, t2=0.4, smax=1.37)
    return f
