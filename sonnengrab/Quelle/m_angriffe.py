"""Angriffseffekte der versunkenen Wüste (RuneFX-Format)."""
import numpy as np
from common import *
from fx import FX, ease, out, pop

ALL = []
def fx(fn):
    ALL.append(fn); return fn

ICE, ICE2, GLW, GLW2, WHT, DEEP = '#e3c48e', '#f3dfb2', '#ffcf6a', '#fff0c0', '#ffffff', '#b98d55'
SAND, SAND2, GIFT, GIFT2, FLUCH, FLUCH2, ROT = '#d9b27a', '#f0d6a0', '#7ad84a', '#c8ff80', '#9a6cff', '#58f0d8', '#ff3a1a'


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




def dust(ph, n=8, R=1.0, col=None, a=0.45, rise=0.4, t1=1.0):
    for k in range(n):
        ang = k / n * 360
        ph.add(ico(0.3, 1, col or SAND), True, lambda u, ang=ang: {'t': (np.sin(np.radians(ang)) * R * out(u / t1), 0.15 + rise * u, np.cos(np.radians(ang)) * R * out(u / t1)),
                                                                  's': 0.4 + 1.3 * u * (1 - ease((u - 0.6) / 0.4)) + 1e-3}, a, 0.7)


def scarab(s=0.1, col='#2a3a5a'):
    return ico(s, 0, col).s(0.8, 0.5, 1.2) + ico(s * 0.5, 0, '#58f0d8').s(1, 0.5, 1).t(0, s * 0.4, 0) + extrude([(0, 0), (s * 1.2, s * 0.3), (s * 0.8, -s * 0.6)], 0.005, '#c9e8e0').t(s * 0.3, s * 0.4, 0) + extrude([(0, 0), (-s * 0.8, -s * 0.6), (-s * 1.2, s * 0.3)], 0.005, '#c9e8e0').t(-s * 0.3, s * 0.4, 0)


# ====================================================================== Gegner
@fx
def mumienhieb():
    f = FX('mumienhieb', 'Mumienhieb', 'MummyGuard', 'Nahkampf', 'Schlag der Mumie: Binden peitschen, Grabstaub wirbelt (impact).', '#e3d6b4')
    ph = f.phase('impact', 0.6)
    for k in range(4):
        strip = plane(0.08, 0.9, 1, 4, '#e8dcc0').r(90, 0, 0).t(0, -0.45, 0)
        ph.add(strip.r(0, 0, -60 + k * 40), False, lambda u, k=k: {'r': (0, 0, -60 + k * 40 + 80 * out(u / 0.5)), 's': (1 - ease((u - 0.5) / 0.5)) + 1e-3, 't': (0, 0.5, 0)})
    dust(ph, 6, 0.8, '#cfc0a0', 0.45)
    glow_sphere(ph, 0.45, '#cfc0a0', 0.4, t1=0.15, t2=0.45, smax=1.0)
    return f


@fx
def skorpionstich():
    f = FX('skorpionstich', 'Skorpionstich', 'SandScorpion', 'Nahkampf', 'Giftstich des Sandskorpions: grüner Spritzer und Tropfen (impact).', GIFT)
    ph = f.phase('impact', 0.5)
    glow_sphere(ph, 0.4, GIFT, 0.65, t1=0.12, t2=0.4, smax=1.0)
    burst(ph, 9, 0.8, 3, 0.18, GIFT2, glow=True)
    for k in range(5): ph.add(shard(0.35, 0.05, GIFT).r(0, k * 72, 25), False, lambda u: {'s': pop(u, 0, 0.15, 0.6, 1.0) + 1e-3})
    return f


@fx
def kobragift():
    f = FX('kobragift', 'Kobragift', 'SandCobra', 'Geschoss', 'Gespuckter Giftklumpen der Wüstenkobra (Bogenflug, Projektil w4gift): Aufladen im Maul (cast), Flug (flight), Lache am Boden (impact).', GIFT)
    ph = f.phase('cast', 0.45)
    ph.add(ico(0.12, 1, GIFT2), True, lambda u: {'s': 0.3 + pop(u, 0, 0.4, 0.7, 1.0)}, 0.8, 0.8)
    for k in range(4): ph.add(ico(0.03, 0, GIFT), True, lambda u, k=k: {'t': (np.sin(k * 1.6) * 0.2 * (1 - u), np.cos(k * 1.6) * 0.2 * (1 - u), 0), 's': u + 1e-3}, 0.9)
    ph = f.phase('flight', 0.5)
    ph.add(ico(0.16, 1, GIFT).s(1, 1, 1.3), False, lambda u: {'s': (1 + 0.15 * np.sin(u * 12.56), 1 - 0.1 * np.sin(u * 12.56), 1), 'r': (0, 0, 360 * u)})
    ph.add(ico(0.26, 1, GIFT2), True, lambda u: {}, 0.5, 0.9)
    for k in range(4):
        off = k / 4
        ph.add(ico(0.06, 0, GIFT), True, lambda u, off=off, k=k: {'t': (np.sin(k * 2) * 0.08, np.cos(k) * 0.08, 0.6 * ((u + off) % 1)), 's': 1 - ((u + off) % 1) + 1e-3}, 0.8)
    ph = f.phase('impact', 1.2)
    ph.add(disc(0.9, 14, GIFT).t(0, 0.03, 0), True, lambda u: {'s': out(u / 0.2) * (1 - ease((u - 0.7) / 0.3)) + 1e-3}, 0.6, 0.5)
    for k in range(5): ph.add(ico(0.08, 0, GIFT2).t(np.cos(k * 1.3) * 0.5, 0.05, np.sin(k * 1.3) * 0.5), True, lambda u, k=k: {'t': (0, 0.4 * ((u * 2 + k / 5) % 1), 0), 's': 1 - ((u * 2 + k / 5) % 1) + 1e-3}, 0.8)
    burst(ph, 6, 0.6, 7, 0.15, GIFT2, 0.0, 0.4, glow=True)
    return f


@fx
def schakalbiss():
    f = FX('schakalbiss', 'Schakalbiss', 'DesertJackal', 'Nahkampf', 'Biss des Schakals: zwei goldene Sicheln schnappen zu (impact).', '#ffd75a')
    ph = f.phase('impact', 0.45)
    for sy in (1, -1):
        arc = torus(0.4, 0.04, 12, 3, '#ffd75a', arc=150).r(90, 0, 0)
        ph.add(arc.r(0, 0, 90 * sy), True, lambda u, sy=sy: {'t': (0, sy * 0.3 * (1 - out(u / 0.35)), 0), 'r': (0, -75, 0), 's': (1 - ease((u - 0.6) / 0.4)) + 1e-3}, 0.9)
    burst(ph, 6, 0.7, 13, 0.15, SAND2)
    return f


@fx
def grabfluch():
    f = FX('grabfluch', 'Grabfluch', 'TombWraith', 'Geschoss', 'Fluchgeschoss des Grabgeists (gerade, Projektil w4fluch): violette Glyphen sammeln sich (cast), Totenkopf-Irrlicht fliegt (flight), Fluchring beim Treffer (impact).', FLUCH)
    ph = f.phase('cast', 0.55)
    ph.add(ico(0.12, 1, FLUCH2), True, lambda u: {'s': 0.3 + pop(u, 0, 0.4, 0.7, 1.0)}, 0.8, 0.8)
    for k in range(5): ph.add(glyph(k, 0.12, 0.012, FLUCH, 'solid').t(0, 0, 0.0), True, lambda u, k=k: {'t': (np.sin(k * 1.26 + u * 6) * 0.3 * (1 - u), np.cos(k * 1.26 + u * 6) * 0.3 * (1 - u), 0), 's': 0.3 + u}, 0.9)
    ph = f.phase('flight', 0.6)
    skull = ico(0.13, 1, '#e8e0f4').s(1, 1, 1.1) + ico(0.035, 0, FLUCH2).t(0.05, 0.02, -0.11) + ico(0.035, 0, FLUCH2).t(-0.05, 0.02, -0.11)
    ph.add(skull, False, lambda u: {'s': 1 + 0.1 * np.sin(u * 12.56)})
    ph.add(lathe([(0.0, 0), (0.2, 0.15), (0.1, 0.6), (0, 1.1)], 6, FLUCH).r(90, 0, 0), True, lambda u: {'r': (0, 0, 720 * u)}, 0.6, 0.6)
    for k in range(5):
        off = k / 5
        ph.add(ico(0.035, 0, FLUCH2), True, lambda u, off=off, k=k: {'t': (np.sin(k * 2.1) * 0.15, np.cos(k * 1.3) * 0.15, 1.0 * ((u + off) % 1)), 's': 1 - ((u + off) % 1) + 1e-3}, 0.9)
    ph = f.phase('impact', 0.6)
    glow_sphere(ph, 0.5, FLUCH, 0.6, t1=0.12, t2=0.5, smax=1.2)
    ring(ph, 1.0, 0.04, FLUCH2, True, 0.0, 0.45, 0.2, 1.0, 0.0, 0.8)
    for k in range(6): ph.add(glyph(k + 6, 0.2, 0.02, FLUCH, 'solid').t(0, 0, 0.8).r(0, k * 60, 0), True, lambda u: {'r': (0, 120 * u, 0), 's': pop(u, 0.1, 0.3, 0.6, 1.0) + 1e-3}, 0.9)
    return f


@fx
def chepesch():
    f = FX('chepesch', 'Chepesch-Hieb', 'TombGuardian', 'Nahkampf', 'Sichelschwert des Grabwächters: goldene Hiebsichel (cast, Clip Attack), Rundhieb (area, Clip Sweep), Funken (impact).', '#ffd75a')
    ph = f.phase('cast', 0.45)
    sw = torus(1.3, 0.06, 18, 3, '#ffe08a', arc=170); sw.V[:, 1] *= 0.15
    ph.add(sw.r(0, 0, 90).r(0, 90, 0), True, lambda u: {'r': (-120 * out(u / 0.6) + 60, 0, 0), 's': (1 - ease((u - 0.5) / 0.5)) + 1e-3}, 0.85, 0.2)
    ph = f.phase('area', 0.55, loop=False)
    m = torus(1.0, 0.05, 24, 3, '#ffe08a', arc=300); m.V[:, 1] *= 0.2
    ph.add(m.t(0, 1.0, 0), True, lambda u: {'r': (0, 200 * out(u), 0), 's': (0.6 + 0.4 * out(u)) * (1 - ease((u - 0.6) / 0.4)) + 1e-3}, 0.85, 0.1)
    ph = f.phase('impact', 0.45)
    glow_sphere(ph, 0.4, '#ffd75a', 0.6, t1=0.12, t2=0.4, smax=1.0)
    burst(ph, 10, 0.9, 5, 0.18, '#ffe08a', glow=True)
    return f


@fx
def golemfaust():
    f = FX('golemfaust', 'Golemfaust', 'SandGolem', 'Nahkampf', 'Faustschlag des Sandgolems: Sandexplosion mit Brocken (impact).', SAND)
    ph = f.phase('impact', 0.8)
    dust(ph, 8, 1.1, SAND, 0.5)
    for k in range(7): ph.add(rock(0.15, 0, 1.0, 0.3, k + 30, '#b98d55', 'solid', False), False, lambda u, k=k: {'t': (np.sin(k * 0.9) * 1.1 * out(u), 0.5 * np.sin(np.pi * min(1, u * 1.3)), np.cos(k * 0.9) * 1.1 * out(u)), 'r': (300 * u, 200 * u, 0), 's': (1 - ease((u - 0.7) / 0.3)) + 1e-3})
    glow_sphere(ph, 0.6, '#ffcf6a', 0.4, t1=0.1, t2=0.4, smax=1.2)
    return f


@fx
def golemstampf():
    f = FX('golemstampf', 'Sandstampfen', 'SandGolem', 'Fläche', 'Stampfen des Sandgolems: Schockwelle mit aufbrechenden Sandsteinzacken (area, Radius 1) und Staub (impact).', SAND)
    ph = f.phase('area', 1.2, loop=False)
    ring(ph, 1.0, 0.07, '#ffcf6a', True, 0.0, 0.5, 0.05, 1.0, 0.03, 0.8)
    ph.add(disc(1.0, 20, SAND2).t(0, 0.02, 0), True, lambda u: {'s': out(u / 0.4) + 1e-3}, 0.35, 0.8)
    for k in range(14):
        a_ = k / 14 * 360; r = 0.8 + 0.15 * (k % 2)
        sp = lathe([(0.12, 0), (0.08, 0.3), (0, 0.55 + 0.2 * (k % 3))], 4, '#c79a5a' if k % 2 else '#e0bb7a').t(np.sin(np.radians(a_)) * r, 0, np.cos(np.radians(a_)) * r)
        ph.add(sp, False, lambda u, k=k: {'t': (0, -0.7 + 0.7 * out((u - 0.05 - k * 0.012) / 0.25), 0), 's': (1 - ease((u - 0.75) / 0.25)) + 1e-3})
    ph = f.phase('impact', 0.7)
    dust(ph, 8, 0.9, SAND, 0.45)
    return f


@fx
def kaeferbiss():
    f = FX('kaeferbiss', 'Käferbiss', 'SwarmScarab', 'Nahkampf', 'Biss eines Schwarmskarabäus: kleine türkise Funken (impact, klein).', FLUCH2)
    ph = f.phase('impact', 0.35)
    glow_sphere(ph, 0.25, FLUCH2, 0.6, t1=0.1, t2=0.3, smax=0.8)
    burst(ph, 5, 0.4, 3, 0.1, FLUCH2, glow=True)
    return f


# ====================================================================== Kheret
@fx
def scherenhieb():
    f = FX('scherenhieb', 'Scherenhieb', 'ScarabKing', 'Nahkampf', 'Scherenhieb des Skarabäuskönigs (Angriff 0): zwei goldene Scheren schnappen über den Boden (area, Radius 1 vor dem Boss) mit Treffer (impact).', '#ffd75a')
    ph = f.phase('area', 0.7, loop=False)
    for sx in (-1, 1):
        m = torus(1.0, 0.08, 20, 3, '#ffe08a', arc=110); m.V[:, 1] *= 0.25
        ph.add(m.r(0, 90 + sx * 35, 0).t(0, 0.4, 0), True, lambda u, sx=sx: {'r': (0, -sx * 70 * out(u / 0.55), 0), 's': (1 - ease((u - 0.6) / 0.4)) + 1e-3}, 0.9, 0.1)
    burst(ph, 8, 1.0, 21, 0.3, SAND2, 0.3, 0.9)
    ph = f.phase('impact', 0.55)
    glow_sphere(ph, 0.7, '#ffd75a', 0.6, t1=0.15, t2=0.5, smax=1.37)
    burst(ph, 10, 1.1, 22, 0.35, '#ffe08a', glow=True)
    return f


@fx
def eingraben():
    f = FX('eingraben', 'Eingraben', 'ScarabKing', 'Fläche', 'Eingraben und Hervorbrechen (Angriff 1): Sandstrudel, wo Kheret versinkt (area, Radius 1), und Ausbruch mit Sandfontäne, wo er auftaucht (impact).', SAND)
    ph = f.phase('area', 1.4, loop=False)
    for k in range(4):
        arm = tube([(np.cos(t) * (1.0 - t * 0.12), 0.04, np.sin(t) * (1.0 - t * 0.12)) for t in np.linspace(0, 6.0, 12)], 0.05, 3, SAND2 if k % 2 else SAND, r_end=0.015, caps=False)
        ph.add(arm.r(0, k * 90, 0), True, lambda u: {'r': (0, -540 * u, 0), 's': pop(u, 0, 0.15, 0.75, 1.0) + 1e-3}, 0.8)
    dust(ph, 6, 0.9, SAND, 0.4, 0.8)
    ph = f.phase('impact', 1.0)
    for k in range(10):
        ph.add(lathe([(0.15, 0), (0.1, 0.8), (0, 1.6)], 5, SAND).t(np.cos(k * 0.63) * 0.5, 0, np.sin(k * 0.63) * 0.5).r(np.cos(k) * 15, 0, np.sin(k) * 15), True,
               lambda u, k=k: {'s': (1, pop(u, 0, 0.15, 0.4, 0.9) * (1 + 0.5 * (k % 3)) + 1e-3, 1)}, 0.7, 0.5)
    for k in range(8): ph.add(rock(0.2, 0, 1.0, 0.3, k + 50, '#b98d55', 'solid', False), False, lambda u, k=k: {'t': (np.sin(k * 0.78) * 1.3 * out(u), 1.6 * np.sin(np.pi * min(1, u * 1.2)), np.cos(k * 0.78) * 1.3 * out(u)), 'r': (300 * u, 0, 200 * u), 's': (1 - ease((u - 0.75) / 0.25)) + 1e-3})
    dust(ph, 8, 1.2, SAND, 0.5, 0.8)
    return f


@fx
def giftsalve():
    f = FX('giftsalve', 'Giftsalve', 'ScarabKing', 'Geschoss', 'Giftsalve (Angriff 2): grünes Glühen im Maul (cast), mehrere Giftkugeln im Fächer (flight), grüne Lache (impact).', GIFT)
    ph = f.phase('cast', 0.7)
    ph.add(ico(0.35, 1, GIFT2), True, lambda u: {'s': 0.3 + 1.0 * ease(u)}, 0.8, 0.8)
    for k in range(8): ph.add(ico(0.05, 0, GIFT), True, lambda u, k=k: {'t': (np.sin(k * 0.79 + u * 4) * 0.8 * (1 - u), np.cos(k * 0.79 + u * 4) * 0.8 * (1 - u), 0), 's': u + 1e-3}, 0.9)
    ph = f.phase('flight', 0.5)
    ph.add(ico(0.22, 1, GIFT), False, lambda u: {'s': 1 + 0.12 * np.sin(u * 12.56)})
    ph.add(lathe([(0, 0), (0.3, 0.2), (0.15, 0.7), (0, 1.3)], 6, GIFT2).r(90, 0, 0), True, lambda u: {'r': (0, 0, 360 * u)}, 0.55, 0.6)
    ph = f.phase('impact', 1.0)
    ph.add(disc(1.0, 16, GIFT).t(0, 0.03, 0), True, lambda u: {'s': out(u / 0.2) * (1 - ease((u - 0.7) / 0.3)) + 1e-3}, 0.55, 0.5)
    glow_sphere(ph, 0.6, GIFT2, 0.55, t1=0.12, t2=0.45, smax=1.2)
    burst(ph, 9, 0.9, 25, 0.2, GIFT2, glow=True)
    return f


@fx
def sandwirbel():
    f = FX('sandwirbel', 'Sandwirbel', 'ScarabKing', 'Fläche', 'Sandwirbel (Angriff 3): kreisender Sandsturm um Kheret (area, Radius 1, Höhe 2,5).', SAND)
    ph = f.phase('area', 1.6)
    ph.add(disc(1.0, 24, SAND2).t(0, 0.02, 0), True, lambda u: {}, 0.25, 0.6)
    for j in range(3):
        band = lathe([(0.95 - j * 0.15, 0), (0.85 - j * 0.15, 0.8 + j * 0.5)], 14, SAND if j != 1 else SAND2, cap0=False, cap1=False)
        ph.add(band.t(0, j * 0.3, 0), True, lambda u, j=j: {'r': (0, 360 * u * (2 - j % 2 * 3), 0)}, 0.25, 0.2)
    for k in range(24):
        off = k / 24; r = 0.25 + 0.7 * ((k * 37) % 10) / 10; h = 0.1 + 2.2 * ((k * 53) % 10) / 10
        ph.add(shard(0.14, 0.03, SAND2), k % 3 == 0, lambda u, off=off, r=r, h=h: {'t': (np.sin(2 * np.pi * (u * 2 + off)) * r, h, np.cos(2 * np.pi * (u * 2 + off)) * r), 'r': (0, 720 * (u + off), 70)}, 0.9)
    return f


@fx
def kaeferschwarm():
    f = FX('kaeferschwarm', 'Skarabäenschwarm', 'ScarabKing', 'Geschoss', 'Skarabäenschwarm (Angriff 4): eine Wolke surrender Käfer fliegt nach -Z (flight) und fällt über das Ziel her (area, Radius 1).', FLUCH2)
    ph = f.phase('flight', 0.8)
    rng = np.random.default_rng(3)
    for k in range(14):
        off = rng.uniform(); rx, ry, rz = rng.uniform(-0.5, 0.5, 3)
        ph.add(scarab(0.08), False, lambda u, off=off, rx=rx, ry=ry, rz=rz: {'t': (rx + 0.15 * np.sin(2 * np.pi * (u * 3 + off)), ry + 0.15 * np.cos(2 * np.pi * (u * 4 + off)), rz * 1.5), 'r': (0, 30 * np.sin(2 * np.pi * (u * 2 + off)), 0)})
    ph.add(ico(0.7, 1, '#2a4a6a'), True, lambda u: {'s': 1 + 0.1 * np.sin(u * 12.56)}, 0.3, 0.9)
    ph = f.phase('area', 1.6)
    for k in range(18):
        off = k / 18; r = 0.3 + 0.6 * ((k * 7) % 10) / 10
        ph.add(scarab(0.07), False, lambda u, off=off, r=r: {'t': (np.sin(2 * np.pi * (u * 2 + off)) * r, 0.1 + 0.5 * abs(np.sin(2 * np.pi * (u * 3 + off))), np.cos(2 * np.pi * (u * 2 + off)) * r), 'r': (0, -360 * (u * 2 + off), 0)})
    ph.add(disc(1.0, 20, '#2a4a6a').t(0, 0.02, 0), True, lambda u: {}, 0.3, 0.5)
    return f


@fx
def sandregen():
    f = FX('sandregen', 'Sandregen', 'ScarabKing', 'Fläche', 'Phase 2 (66 %): Sand und Brocken fallen von der Höhlendecke. Warnkreis am Boden (area), fallender Sandklumpen (flight, nach unten ausrichten), Aufprall (impact).', SAND)
    ph = f.phase('area', 1.2)
    ph.add(disc(1.0, 24, SAND2).t(0, 0.03, 0), True, lambda u: {}, 0.2, 0.0)
    ph.add(torus(1.0, 0.04, 24, 3, '#ffcf6a').s(1, 0.25, 1).t(0, 0.04, 0), True, lambda u: {}, 0.9)
    ph.add(torus(1.0, 0.035, 24, 3, SAND2).s(1, 0.25, 1).t(0, 0.05, 0), True, lambda u: {'s': 1.0 - 0.95 * u}, 0.8)
    ph = f.phase('flight', 0.5)
    ph.add(rock(0.35, 1, 1.0, 0.25, 9, '#b98d55', 'solid', False), False, lambda u: {'r': (360 * u, 0, 180 * u)})
    ph.add(lathe([(0, 0.2), (0.35, 0.6), (0, 2.6)], 6, SAND).r(90, 0, 0), True, lambda u: {}, 0.45, 0.6)
    ph = f.phase('impact', 0.8)
    dust(ph, 8, 1.1, SAND, 0.5)
    burst(ph, 10, 1.1, 31, 0.3, '#c79a5a')
    ring(ph, 1.0, 0.06, '#ffcf6a', True, 0, 0.35, 0.2, 1.0, 0.02, 0.8)
    return f


@fx
def totenruf():
    f = FX('totenruf', 'Totenruf', 'ScarabKing', 'Fläche', 'Phase 3 (33 %, „Kheret ruft die Toten!“): ein Kreis aus violetten Glyphen bricht auf, Geisterlicht steigt (area, Radius 1, einmalig). Auch für das Erscheinen der gerufenen Mumien.', FLUCH)
    ph = f.phase('area', 1.8, loop=False)
    ring(ph, 1.0, 0.06, FLUCH, True, 0.0, 0.4, 0.3, 1.0, 0.03, 0.9)
    for k in range(10):
        ph.add(glyph(k, 0.3, 0.03, FLUCH2, 'solid').t(0, 0.2, 0.85).r(0, k * 36, 0), True, lambda u, k=k: {'t': (0, 1.2 * ease((u - 0.2) / 0.8), 0), 's': pop(u, 0.05 + k * 0.02, 0.25, 0.7, 1.0) + 1e-3, 'r': (0, 60 * u, 0)}, 0.9)
    ph.add(lathe([(0.9, 0), (0.6, 2.5)], 12, FLUCH, cap0=False, cap1=False), True, lambda u: {'s': (1, pop(u, 0, 0.25, 0.6, 1.0) + 1e-3, 1)}, 0.35, 0.3)
    return f


@fx
def sandbann():
    f = FX('sandbann', 'Sandbann', 'alle', 'Warnung', 'Warnkreis für Flächenangriffe der Wüste (Radius 1): Sandglyphen kreisen, der Innenring zieht sich zusammen. Mit der Ansagezeit als life abspielen.', '#ffcf6a')
    ph = f.phase('area', 1.0)
    ph.add(disc(1.0, 28, '#ffcf6a').t(0, 0.02, 0), True, lambda u: {}, 0.16, 0.0)
    ph.add(torus(1.0, 0.035, 28, 3, '#fff0c0').s(1, 0.25, 1).t(0, 0.03, 0), True, lambda u: {}, 0.95)
    ph.add(torus(1.0, 0.03, 28, 3, '#ffcf6a').s(1, 0.25, 1).t(0, 0.03, 0), True, lambda u: {'s': 1 - 0.9 * u}, 0.8)
    for k in range(6): ph.add(glyph(k, 0.22, 0.02, '#fff0c0', 'solid').r(-90, 0, 0).t(0, 0.04, 0.82).r(0, k * 60, 0), True, lambda u: {'r': (0, 60 * u, 0)}, 0.9)
    return f


# ====================================================================== Fallen und Ablauf
@fx
def pfeilfalle():
    f = FX('pfeilfalle', 'Pfeilfalle', 'Falle', 'Geschoss', 'Pfeil aus der Pfeilwand im Eingangsgang (flight nach -Z) mit Einschlag (impact). Für fx f4pfeil.', '#ffd75a')
    ph = f.phase('flight', 0.4)
    arrow = cyl(0.015, 0.8, 4, col='#8a5a32').r(90, 0, 0).t(0, 0, -0.4) + cone(0.04, 0.14, 4, '#c99324').r(-90, 0, 0).t(0, 0, -0.42)
    for k in range(3): arrow = arrow + extrude([(0, 0), (0.06, 0.1), (0, 0.16)], 0.005, '#b5482e').r(0, 90, 0).r(0, 0, k * 120).t(0, 0, 0.32)
    ph.add(arrow, False, lambda u: {'r': (0, 0, 360 * u)})
    ph.add(lathe([(0, 0), (0.05, 0.1), (0, 0.8)], 4, '#fff0c0').r(90, 0, 0).t(0, 0, 0.2), True, lambda u: {}, 0.4, 0.6)
    ph = f.phase('impact', 0.4)
    burst(ph, 6, 0.5, 41, 0.12, SAND2)
    glow_sphere(ph, 0.25, SAND2, 0.4, t1=0.1, t2=0.35, smax=0.8)
    return f


@fx
def reliktstrahl():
    f = FX('reliktstrahl', 'Reliktstrahl', 'SG_Sonnenstein', 'Strahl', 'Aufgeladener Sonnenstein: Lichtsäule nach oben durch die Pyramidenspitze (beam entlang +Y, Länge 1, mit at/to spannen) und Ladekreis am Altar (area, Radius 1, 16 s laden).', '#ffd75a')
    ph = f.phase('area', 2.0)
    ring(ph, 1.0, 0.05, '#ffd75a', True, 0.0, 1.0, 0.3, 1.0, 0.03, 0.9)
    for k in range(8): ph.add(glyph(k, 0.22, 0.02, '#ffe08a', 'solid').r(-90, 0, 0).t(0, 0.05, 0.75).r(0, k * 45, 0), True, lambda u: {'r': (0, 90 * u, 0)}, 0.9)
    for k in range(6): ph.add(ico(0.04, 0, '#fff0c0').t(np.cos(k) * 0.6, 0.1, np.sin(k) * 0.6), True, lambda u, k=k: {'t': (0, 1.5 * ((u * 2 + k / 6) % 1), 0), 's': 1 - ((u * 2 + k / 6) % 1) + 1e-3}, 0.9)
    ph = f.phase('beam', 0.6)
    ph.add(lathe([(0.12, 0), (0.1, 1.0)], 8, '#fff6d8', cap0=False, cap1=False), True, lambda u: {'s': (1 + 0.15 * np.sin(u * 12.56), 1, 1 + 0.15 * np.sin(u * 12.56))}, 0.9, 0.0)
    ph.add(lathe([(0.3, 0), (0.25, 1.0)], 10, '#ffd75a', cap0=False, cap1=False), True, lambda u: {'r': (0, 360 * u, 0)}, 0.35, 0.0)
    for k in range(5): ph.add(ico(0.05, 0, '#fff0c0'), True, lambda u, k=k: {'t': (0.15 * np.cos(k), ((u + k / 5) % 1), 0.15 * np.sin(k)), 's': 1}, 0.9)
    return f


@fx
def einsturz():
    f = FX('einsturz', 'Bodeneinsturz', 'SG_Einsturzboden', 'Einschlag', 'Der Hallenboden bricht ein (Radius 1 = Lochrand, im Spiel auf 4,6 skalieren): Staubwolke, fallende Brocken, rote Glut von unten (impact, 2 s).', '#ff3a1a')
    ph = f.phase('impact', 2.0)
    for k in range(12):
        a_ = k / 12 * 2 * np.pi
        ph.add(box(0.25, 0.06, 0.25, '#dccaa3').t(np.cos(a_) * 0.6, 0, np.sin(a_) * 0.6), False, lambda u, a_=a_, k=k: {'t': (0, -3.5 * ease((u - 0.05 * (k % 4)) / 0.8), 0), 'r': (200 * u, k * 30, 150 * u), 's': (1 - ease((u - 0.8) / 0.2)) + 1e-3})
    dust(ph, 10, 1.2, '#dccaa3', 0.5, 0.6)
    ph.add(disc(1.0, 18, '#ff3a1a').t(0, -1.5, 0), True, lambda u: {'s': ease((u - 0.3) / 0.6) + 1e-3}, 0.6, 0.6)
    for k in range(6): ph.add(ico(0.06, 0, '#ff8a3a').t(np.cos(k) * 0.5, -1.0, np.sin(k) * 0.5), True, lambda u, k=k: {'t': (0, 2.0 * ((u * 2 + k / 6) % 1), 0), 's': 1 - ((u * 2 + k / 6) % 1) + 1e-3}, 0.9)
    return f
