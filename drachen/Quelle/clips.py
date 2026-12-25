"""Alle Bewegungen beider Drachen. Zeiten = Clipzeit; Angriffe laufen im Spiel mit Rate 1,2 (die neuen mit 1,0).
Aufruf zum Ansehen: python3 clips.py lava|phoenix <aus.jpg> Clip [Clip …]"""
import sys
import numpy as np
from math import sin, cos, pi, exp
import bewegung as B
from bewegung import Haltung, folge, bogen, weich, Rig, Kette
import skelett
TAU = 2 * pi
A3 = lambda *a: np.array(a, float)
RUHE = {}   # Ruhelage von Kopf und Hüfte des Drachen, der gerade eingerichtet ist


# ================================================================ Drache einrichten
def rig(wer):
    S = skelett.lava() if wer == 'lava' else skelett.phoenix(); S.kiefer = 24.0; lava = wer == 'lava'; sch = [f'Tail{i + 1}' for i in range(sum(b[0].startswith('Tail') for b in S.B))]; ke = [Kette(sch, S.schwanz[-1], hz=(4.2, 1.35), d=.62, masse=.45, wind=.05, boden=(1.0, .16))]
    if not lava: ke += skelett.federketten(S, Kette)
    RUHE.update(kopf=S['Head'].copy(), huefte=S['Hips'].copy(), phoenix=not lava); r = Rig(S, lid=skelett.LID, ketten=ke, bodenfrei=.12); r.wer = wer; r.ho = 0 if lava else 1; return r


def steh(ph=0):
    """Grundhaltung am Boden: Flügel halb gefaltet, Handgelenke hoch, Hals im S, Schwanz frei über dem Boden."""
    h = Haltung(); h.fluegel(46, 10, 0, .70, .55, -22, 3); h.k = A3(0, -.08, -.10); h.hals = A3(4, 0); h.s = A3(-4, 0, -1.6, 0); h.s2 = A3(3.0, 0); h.maul = 3; return h


def atem(h, a, st=1.0):
    """Atmen: a -1..1."""
    h.brust += .035 * st * (a + 1); h.kehle += .02 * st * (a + 1); h.h = h.h + A3(0, .022 * a * st, 0); h.r = h.r + A3(-1.1 * a * st, 0, 0); h.k = h.k + A3(0, .035 * a * st, 0)
    for s in 'LR': h.w[s][0] += 1.4 * a * st
    return h


def blinzeln(t, *z): return max([0.0] + [max(0, 1 - abs(t - q) / .09) for q in z])
def ruck(t, t0, f=9, d=6, a=1.0): return 0.0 if t < t0 else a * exp(-(t - t0) * d) * sin((t - t0) * f * TAU)   # Nachbeben nach einem Schlag
def zittern(t, a=1.0, f=11): return a * (sin(t * f * TAU) + .5 * sin(t * f * 1.7 * TAU + 1)) / 1.5


# ================================================================ Stehen, Gehen, Laufen
def idle(t):
    w = TAU * t / 6; h = steh(); atem(h, sin(2 * w), 1.25); h.h = h.h + A3(.07 * sin(w), -.02, .03 * cos(w)); h.hd = h.hd + A3(0, 1.5 * sin(w + .5), 1.6 * sin(w)); blick = 13 * sin(w + .7) + 5 * sin(2 * w); h.kd = A3(3 + 3 * sin(2 * w - .5), blick, 3.0 * sin(w)); h.k = h.k + A3(.22 * sin(w + .5), .08 * sin(w * 2 - .7), .06 * cos(w)); h.hals = h.hals + A3(0, 5 * sin(w + .3))
    h.s[1] = 7 * sin(w); h.s[3] = 3.4 * sin(w - .5); h.s2 = A3(3 + 1.6 * sin(2 * w - 1), 6.5 * sin(w - 1.5)); h.lid = max(blinzeln(t, 1.7, 1.95, 4.6), .08); h.maul = 4 + 2.5 * max(0, sin(2 * w)); z = bogen(t, (3.05, 0), (3.2, 1), (3.4, 1), (3.6, 0)); h.maul += 7 * z; h.zunge = A3(-6 * z, 10 * z * sin(t * 26))
    sch = bogen(t, (3.9, 0), (4.25, 1), (4.5, .35), (4.7, .7), (5.3, 0))   # Flügel schütteln und neu anlegen
    for s, sg in (('L', 1), ('R', -1)): h.w[s] = h.w[s] + A3(9 * sch + 1.5 * sin(w + sg), 0, 0, -.16 * sch, .2 * sch, 0, 0)
    return h


def schritt(ph, duty, weg, hoch):
    """Fußbahn: ph 0..1, Stand von 0 bis duty. -> (z, y, Rollen, Zehen, Last)"""
    if ph < duty: u = ph / duty; r = bogen(u, (0, -7), (.16, 0), (.72, 0), (1, 30)); return weg * (.5 - u), .0 + .14 * weich((u - .80) / .2), r, -min(0, -r) * .5 if r > 0 else 0, 1.0
    u = (ph - duty) / (1 - duty); return weg * (-.5 + weich(u) ** .95), .14 * (1 - weich(u * 4)) + hoch * sin(pi * u ** .8) ** 1.2, bogen(u, (0, 30), (.4, 42), (.85, -14), (1, -7)), bogen(u, (0, 15), (.4, 38), (.9, -10), (1, 0)), 0.0


def gang(dauer, tempo, duty, versatz, hoch, wucht, vorbeugen):
    weg = tempo * dauer * duty
    def f(t):
        p = t / dauer; h = steh(); y = 0; roll = 0
        for q, o in versatz.items():
            z, yy, r, zeh, last = schritt((p + o) % 1, duty, weg, hoch); sg = 1 if q[1] == 'L' else -1; h.f[q] = A3(-.10 * sg * (1 if q[0] == 'F' else .6), yy, z, r, zeh)
        w = TAU * p; h.h = A3(.07 * sin(w + .6) * wucht, -.10 - .05 * wucht * cos(2 * w + .4), 0); h.hd = A3(vorbeugen + 1.2 * sin(2 * w), 5.0 * sin(w + 1.8) * wucht, 3.6 * sin(w + .6) * wucht); h.r = A3(1.0 * sin(2 * w + 1.4), -8.5 * sin(w + 1.6) * wucht, -4.4 * sin(w + .3) * wucht); h.kf = .35; h.k = A3(.05 * sin(w), -.22 - vorbeugen * .03 + .06 * sin(2 * w - .8), .16 + .07 * sin(2 * w + .5)); h.kd = A3(4 + 2.2 * sin(2 * w - .6), 2.5 * sin(w + 1), 1.5 * sin(w)); h.hals = A3(5, 0)
        h.s = A3(-2, -8 * sin(w + 1.8) * wucht, -1.2, 3.8 * sin(w + .9) * wucht); h.s2 = A3(3 + 1.4 * sin(2 * w), 7.5 * sin(w - .5) * wucht); h.maul = 5 + 2 * sin(2 * w); h.lid = .1; atem(h, sin(2 * w - .6), .6)
        for s, sg in (('L', 1), ('R', -1)): h.w[s] = h.w[s] + A3(3.5 * sin(2 * w + .8) * wucht + 2.5 * sg * sin(w + .4), 0, 0, .03 * sin(2 * w), 0, 0, 0)
        return h
    return f


walk = gang(1.15, 1.45, .66, dict(HL=0, FL=.27, HR=.5, FR=.77), .34, 1.0, 1.0)
move = gang(.9, 3.5, .52, dict(HL=0, FR=.06, HR=.5, FL=.56), .46, 1.25, 4.0)


def charge(t, D=.64):
    """Sturmlauf: Galopp mit gebeugtem Kopf, Flügel eng nach hinten."""
    p = t / D; w = TAU * p; h = steh(); weg = 7.2 * D * .36
    for q, o in dict(HL=0, HR=.90, FL=.50, FR=.40).items(): z, y, r, zeh, _ = schritt((p + o) % 1, .36, weg * 1.0, .62); h.f[q] = A3(0, y, z * (1.05 if q[0] == 'F' else 1) + (.25 if q[0] == 'F' else .35), r, zeh)
    s1 = sin(w + .9); h.h = A3(0, -.16 + .16 * sin(w - .5), .0); h.hd = A3(6 + 8 * s1, 0, 1.5 * sin(w)); h.r = A3(-3 - 11 * sin(w + .7), 0, 0); h.kf = .3; h.k = A3(0, -1.55, .75); h.kd = A3(20 + 3 * sin(w), 0, 0); h.hals = A3(24, 0); h.s = A3(4 - 7 * s1, 0, 1.5, 0); h.s2 = A3(1 + 4 * sin(w - .8), 0); h.wind = 7; h.maul = 16; h.brust = .06; h.fluegel(38 + 7 * sin(w), 32, 0, .84, .25, -20, 4); h.lid = .25; return h


# ================================================================ Schnauben, Schläge, Bisse
def ausholen(seite):
    """Pranke der Seite hochgerissen (1 = links, -1 = rechts), Gewicht auf der anderen."""
    s = 'L' if seite > 0 else 'R'; o = 'R' if seite > 0 else 'L'; h = steh(); h.h = A3(-.22 * seite, -.10, -.30); h.hd = A3(-9, 9 * seite, 5 * seite); h.r = A3(-15, 20 * seite, 10 * seite); h.f['F' + s] = A3(.75 * seite, 2.15, .55, -35, -38); h.am['F' + s] = .15; h.f['F' + o] = A3(-.12 * seite, 0, -.05, 0, 0); h.k = A3(-.55 * seite, .25, -.45); h.kd = A3(8, -20 * seite, -14 * seite); h.hals = A3(-4, -8 * seite); h.s = A3(4, 16 * seite, 0, 3.4 * seite); h.s2 = A3(4, 6 * seite); h.maul = 18; h.brust = .10; h.fluegel(58, 6, 0, .48, .75, -18, 6); h.fluegel(hoch=70, falt=.35, seite=s); return h
def geschlagen(seite):
    s = 'L' if seite > 0 else 'R'; o = 'R' if seite > 0 else 'L'; h = steh(); h.h = A3(.20 * seite, -.42, .55); h.hd = A3(8, -8 * seite, -4 * seite); h.r = A3(13, -24 * seite, -13 * seite); h.f['F' + s] = A3(-1.35 * seite, .04, 1.85, 6, 12); h.f['F' + o] = A3(-.05 * seite, 0, -.35, 14, 8); h.k = A3(.35 * seite, -1.05, .55); h.kd = A3(14, 16 * seite, 10 * seite); h.hals = A3(14, 6 * seite); h.s = A3(8, -20 * seite, 1.5, -4 * seite); h.s2 = A3(3, -8 * seite); h.maul = 26; h.fluegel(62, 18, 0, .55, .6, -26, 8); h.fluegel(hoch=30, falt=.6, seite=s); return h


def attack(t):
    h = folge(t, (0, steh()), (.50, ausholen(1), 'a'), (.62, ausholen(1)), (.80, geschlagen(1), 's'), (1.02, geschlagen(1)), (1.7, steh())); h.k = h.k + A3(0, .10 * ruck(t, .8), 0); h.h = h.h + A3(0, .05 * ruck(t, .8, 5, 7), 0); return h


def zurueck(st=1.0):
    h = steh(); h.h = A3(0, -.16, -.55) * st; h.hd = A3(-4, 0, 0) * st; h.r = A3(-7, 0, 0) * st; h.k = A3(0, .15, -1.05) * st; h.kd = A3(8, 0, 0); h.hals = A3(-14, 0) * st; h.maul = 26; h.s = A3(6, 0, 1.5, 0); h.s2 = A3(4, 0); h.fluegel(56, 14, 0, .62, .6, -24, 4); h.brust = .10; return h
def zugebissen(seite=0):
    h = steh(); h.h = A3(0, -.24, .62); h.hd = A3(6, 0, 0); h.r = A3(9, 0, 0); h.k = A3(.15 * seite, -1.75, 1.55); h.kf = .3; h.kd = A3(22, 6 * seite, 10 * seite); h.hals = A3(22, 0); h.maul = 0; h.s = A3(10, 0, 2, 0); h.s2 = A3(1, 0); h.fluegel(44, 28, 0, .72, .4, -26, 5); h.lid = .6; h.f['FL'] = A3(0, 0, .25, 0, 0); h.f['FR'] = A3(0, 0, .25, 0, 0); return h


def bite(t):
    auf = zugebissen(); auf.maul = 44; auf.lid = .1; auf.k = A3(0, -1.35, 1.05); zieh = zugebissen(); zieh.k = A3(.0, -1.25, .75); zieh.kd = A3(6, 0, 0)
    h = folge(t, (0, steh()), (.34, zurueck(), 'a'), (.48, auf, 's'), (.54, zugebissen()), (.92, zieh), (1.35, steh())); z = bogen(t, (.54, 0), (.62, 1), (.92, .7), (1.0, 0)); h.kd = h.kd + A3(0, 15, 14) * z * sin((t - .54) * 4.2 * TAU); return h   # schüttelt die Beute


def combo(t):
    b = zugebissen(); a = zugebissen(); a.maul = 46; a.k = A3(0, -1.3, 1.1)
    h = folge(t, (0, steh()), (.52, ausholen(-1), 'a'), (.66, ausholen(-1)), (.86, geschlagen(-1), 's'), (.98, geschlagen(-1)), (1.34, ausholen(1), 'w'), (1.44, ausholen(1)), (1.64, geschlagen(1), 's'), (1.78, geschlagen(1)), (2.18, zurueck(1.15), 'w'), (2.32, a, 's'), (2.40, b), (2.72, b), (3.3, steh())); z = bogen(t, (2.4, 0), (2.48, 1), (2.7, .6), (2.8, 0)); h.kd = h.kd + A3(0, 13, 12) * z * sin((t - 2.4) * 4.5 * TAU); h.h = h.h + A3(0, .05, 0) * (ruck(t, .86, 5, 7) + ruck(t, 1.64, 5, 7)); return h


def wirbel(yaw, tief=1.0, zug=0.0):
    """Geduckt im Wirbel: der ganze Körper dreht sich, der Schwanz peitscht hinterher (zug), der Kopf eilt voraus."""
    h = geduckt(.62 * tief); h.am = {q: 1.0 for q in h.am}
    for q in h.f: h.f[q] = A3(0, -h.h[1], 0, 0, 0)
    h.dreh = yaw; h.achse = -.9; h.s = A3(-6, -zug * 14, .4, -zug * 5.0); h.s2 = A3(1.2, -zug * 6.5); h.r = h.r + A3(0, zug * 12, -zug * 7); h.k = h.k + A3(zug * .75, -.15, -.25); h.kd = A3(6, zug * 34, -zug * 12); h.hals = h.hals + A3(0, zug * 12); h.maul = 14 + 16 * abs(zug); h.fluegel(64, 8, 0, .40, .85, -10, 4); return h


def schwanzfeger(t):
    """Holt links aus und wirbelt einmal um sich selbst, der Schwanz fegt in voller Länge herum (0,85–1,35)."""
    def dreht(u): p = min(1, max(0, (u - .66) / .84)); return wirbel(-42 + 402 * (weich(p) * .75 + p * .25), 1.0, bogen(u, (.66, -.35), (.84, 1), (1.30, 1), (1.62, -.25)))
    h = folge(t, (0, steh()), (.12, steh().zu(geduckt(.5), 1)), (.52, wirbel(-42, .9, -.8), 'a'), (.66, dreht), (1.50, dreht, 'l'), (1.66, wirbel(360, .8, -.2)), (2.1, _ganz(steh()))); z = bogen(t, (.7, 0), (.8, 1), (1.4, 1), (1.5, 0))
    for q, o in dict(FL=0, HR=0, FR=.5, HL=.5).items(): h.f[q][1] += z * .34 * max(0, sin(TAU * (t * 3.2 + o)))
    return h


def _ganz(h): h.dreh = 360.0; h.achse = -.9; return h


def aufgebaeumt(st=1.0, vor=0):
    """Auf den Hinterbeinen, Pranken frei, Brust offen."""
    h = steh(); h.h = A3(0, .10, -.55) * st; h.hd = A3(-38, 0, 0) * st; h.r = A3(-15, 0, 0) * st; h.am['FL'] = h.am['FR'] = st; h.f['FL'] = A3(.12, .75, .35, 32, 36) * st; h.f['FR'] = A3(-.12, .75, .35, 32, 36) * st; h.f['HL'] = A3(.22, 0, .30, 0, 0) * st; h.f['HR'] = A3(-.22, 0, .30, 0, 0) * st; h.k = A3(0, 1.55 + vor * -.3, -1.55 + vor) * st; h.kf = .4; h.kd = A3(6, 0, 0); h.hals = A3(2, 0); h.s = A3(26, 0, 2.5, 0) * st; h.s2 = A3(3.5, 0); h.maul = 14; h.brust = .16 * st; h.fluegel(46, -6, 0, .12, 1, 0, 0); return h
def gestampft(tief=1.0):
    h = steh(); h.h = A3(0, -.62, .30) * tief; h.hd = A3(9, 0, 0); h.r = A3(9, 0, 0); h.f['FL'] = A3(.22, 0, .45, 0, 0); h.f['FR'] = A3(-.22, 0, .45, 0, 0); h.k = A3(0, -1.0, .45); h.kd = A3(16, 0, 0); h.hals = A3(14, 0); h.maul = 34; h.s = A3(9, 0, 1.4, 0); h.s2 = A3(2.4, 0); h.fluegel(20, 10, 0, .32, .9, -16, -8); return h


def stomp(t):
    a = aufgebaeumt(1.0); a.fluegel(62, -4, 0, .1, 1, 6, 0); h = folge(t, (0, steh()), (.14, geduckt(.5)), (.58, a, 'a'), (.68, a), (.84, gestampft(), 's'), (1.12, gestampft(.85)), (1.9, steh())); h.h = h.h + A3(0, .07 * ruck(t, .84, 4.5, 6), 0); return h


def cleave(t):
    """Drei wuchtige Hiebe: rechts 1,38, links 2,58, beide 3,78; dazwischen richtet er sich jedes Mal weiter auf."""
    ar, al = ausholen(-1), ausholen(1)
    for x in (ar, al): x.hd = x.hd + A3(-16, 0, 0); x.h = x.h + A3(0, .12, -.25); x.k = x.k + A3(0, .55, -.3); x.fluegel(66, -4, 0, .18, 1, 4, 0)
    g = aufgebaeumt(1.05); g.f['FL'] = A3(.55, 1.75, .45, -20, -34); g.f['FR'] = A3(-.55, 1.75, .45, -20, -34); g.maul = 40; g.fluegel(70, -8, 0, .04, 1, 6, 0); u = gestampft(1.1); u.f['FL'] = A3(-.25, 0, 1.15, 4, 8); u.f['FR'] = A3(.25, 0, 1.15, 4, 8)
    h = folge(t, (0, steh()), (.85, ar, 'a'), (1.16, ar), (1.38, geschlagen(-1), 's'), (1.56, geschlagen(-1)), (2.10, al, 'w'), (2.36, al), (2.58, geschlagen(1), 's'), (2.76, geschlagen(1)), (3.30, g, 'w'), (3.56, g), (3.78, u, 's'), (4.12, u), (4.9, steh())); h.h = h.h + A3(0, .07, 0) * sum(ruck(t, z, 4.5, 6) for z in (1.38, 2.58, 3.78)); h.kd = h.kd + A3(zittern(t, 1.6), 0, 0) * bogen(t, (3.3, 0), (3.4, 1), (3.56, 1), (3.6, 0)); return h


# ================================================================ Rufen, Speien
def geduckt(st=1.0):
    h = steh(); h.h = A3(0, -.62, -.12) * st; h.hd = A3(2, 0, 0) * st; h.r = A3(4, 0, 0) * st; h.k = A3(0, -.75, -.15) * st; h.hals = A3(8, 0) * st; h.kd = A3(6, 0, 0); h.s = A3(6, 0, 1, 0); h.s2 = A3(4, 0); h.fluegel(60, 16, 0, .62, .55, -24, 6); return h


def roar(t):
    """Aufbäumen (0,55), Brüllen 1,08–1,56, dann stampft er auf (1,45)."""
    a = aufgebaeumt(1.0); a.fluegel(54, -8, 0, .05, 1, 4, 0); a.k = A3(0, 1.35, -1.9); a.kd = A3(-16, 0, 0); b = aufgebaeumt(.92); b.k = A3(0, 1.05, -.35); b.kd = A3(4, 0, 0); b.maul = 50; b.kehle = .16; b.lid = .45; b.fluegel(34, 10, 0, .0, 1, -6, -6); b.zunge = A3(8, 0); g = gestampft(.8); g.maul = 46; g.kd = A3(6, 0, 0); g.k = A3(0, -.5, .7); g.fluegel(26, 8, 0, .1, 1, -10, -6)
    h = folge(t, (0, steh()), (.14, geduckt(.6)), (.55, a, 'a'), (.86, a), (1.04, b, 's'), (1.24, b), (1.45, g, 's'), (1.68, g), (2.2, steh())); z = bogen(t, (.98, 0), (1.08, 1), (1.6, 1), (1.8, 0)); h.kd = h.kd + A3(zittern(t, 2.2), zittern(t + .3, 1.6, 9), 0) * z; h.zunge = h.zunge + A3(zittern(t, 9), zittern(t + 1, 8)) * z; h.maul += zittern(t + .5, 2) * z
    for s in 'LR': h.w[s][6] += zittern(t, 4, 8) * z
    return h


def gesogen(st=1.0):
    """Tief einatmen: Brust und Kehle schwellen, Kopf weit zurück."""
    h = steh(); h.h = A3(0, .02, -.55) * st; h.hd = A3(-10, 0, 0) * st; h.r = A3(-14, 0, 0) * st; h.k = A3(0, .62, -1.45) * st; h.kd = A3(-8, 0, 0) * st; h.hals = A3(-12, 0) * st; h.maul = 16; h.brust = .30 * st; h.kehle = .22 * st; h.lid = .5 * st; h.fluegel(60, -2, 0, .25, .9, -4, 0); h.s = A3(10, 0, 2, 0); h.s2 = A3(3, 0); return h
def gespien(quer=0.0, tief=0.0):
    h = steh(); h.h = A3(.0, -.34, .42); h.hd = A3(5, 0, 0); h.r = A3(6, quer * 10, 0); h.k = A3(1.25 * quer, -1.30 - tief, .95 - .35 * abs(quer)); h.kf = .3; h.kd = A3(9, 48.7 * quer, -8 * quer); h.hals = A3(16, 12 * quer); h.maul = 42; h.brust = -.02; h.kehle = .14; h.lid = .35; h.fluegel(58, 22, 0, .42, .8, -22, 6); h.s = A3(4, -10 * quer, 1.0, -2 * quer); h.s2 = A3(2, -4 * quer); h.f['FL'] = A3(.14, 0, .28, 0, 0); h.f['FR'] = A3(-.14, 0, .28, 0, 0); return h


def feuerzittern(h, t, z, st=1.0):
    """Rückstoß des Strahls: Kopf, Hals, Schwingen beben, Glutwellen laufen die Kehle hoch."""
    h.kd = h.kd + A3(zittern(t, 1.4 * st, 9), zittern(t + .4, 1.1 * st, 7), zittern(t + .8, 1.2 * st, 6)) * z; h.k = h.k + A3(.02 * zittern(t, 1, 8), .03 * zittern(t + .2, 1, 7), -.05 * sin(t * 3.1 * TAU)) * z * st; h.kehle += z * .07 * sin(t * 4.2 * TAU); h.zunge = h.zunge + A3(-8 + 5 * sin(t * 9 * TAU), 5 * sin(t * 7 * TAU), 0)[:2] * z; h.maul += z * 2 * sin(t * 8 * TAU)
    for s in 'LR': h.w[s][6] += z * 4 * sin(t * 6 * TAU); h.w[s][0] += z * 2 * sin(t * 2.2 * TAU)
    return h


def breath(t):
    a = gesogen(); b = gespien(); h = folge(t, (0, steh()), (.85, a, 'a'), (1.08, a), (1.26, b, 's'), (3.55, gespien(0, .12)), (4.3, steh())); h.k = h.k + A3(.16 * sin((t - 1.26) * 1.4 * TAU), .06 * sin((t - 1.26) * 2.1 * TAU), 0) * bogen(t, (1.3, 0), (1.6, 1), (3.2, 1), (3.55, 0)); return feuerzittern(h, t, bogen(t, (1.2, 0), (1.32, 1), (3.5, 1), (3.7, 0)))


def breathsweep(t):
    a = gesogen(); a.kd = A3(-4, -46, 6); a.k = a.k + A3(-.9, 0, .15); a.hals = A3(-10, -14); q = bogen(t, (1.08, -1.0), (2.7, 1.0)); q = -1 + 2 * min(1, max(0, (t - 1.08) / 1.62)); s = lambda u: gespien(-1 + 2 * min(1, max(0, (u - 1.08) / 1.62))); h = folge(t, (0, steh()), (.70, a, 'a'), (.92, a), (1.08, s, 's'), (2.7, s, 'l'), (2.86, gespien(1.0)), (3.6, steh())); h.h = h.h + A3(-.12 * q, 0, 0) * bogen(t, (1.0, 0), (1.2, 1), (2.7, 1), (3.1, 0)); return feuerzittern(h, t, bogen(t, (1.0, 0), (1.12, 1), (2.68, 1), (2.85, 0)))


def volley(t):
    """Drei Glutbälle aus dem Maul: 0,96, 1,29, 1,62, der Kopf schnellt jedes Mal vor."""
    a = gesogen(.8); b = gespien(-.30); b.k = b.k + A3(0, .5, .1); c = gespien(.05); c.k = c.k + A3(0, .5, .1); d = gespien(.36); d.k = d.k + A3(0, .5, .1); z = zurueck(.8); z.brust = .16; z.maul = 12; z.kd = A3(-4, 0, 0)
    return folge(t, (0, steh()), (.62, a, 'a'), (.84, a), (.96, b, 's'), (1.03, b), (1.17, z), (1.29, c, 's'), (1.36, c), (1.50, z), (1.62, d, 's'), (1.78, d), (2.4, steh()))


# ================================================================ Flügel, Speer, Schale
def winggust(t):
    """Zwei Orkanschläge im Stand: 0,96 und 1,62."""
    a = aufgebaeumt(.75); a.fluegel(72, -10, -8, 0, 1, 14, 0); a.k = A3(0, 1.0, -1.35); a.maul = 10; b = aufgebaeumt(.52); b.fluegel(-20, -26, 16, .0, 1, 26, -14); b.k = A3(0, .9, -.15); b.kd = A3(12, 0, 0); b.maul = 30; b.h = A3(0, .2, -.15); m = aufgebaeumt(.65); m.fluegel(26, 16, -14, .45, .8, -6, 10); m.k = A3(0, 1.0, -.9)
    return folge(t, (0, steh()), (.20, geduckt(.6)), (.66, a, 'a'), (.78, a), (.98, b, 1.7), (1.08, b), (1.24, m), (1.42, a), (1.47, a), (1.64, b, 1.7), (1.78, b), (2.6, steh()))


def leap(t):
    """Sprung: duckt sich, stößt sich mit einem Flügelschlag ab (0,9), schlägt ein (1,8). Den Weg macht das Spiel, die Höhe der Clip."""
    d = geduckt(1.15); d.fluegel(74, -4, 0, .15, 1, 8, 0); d.k = d.k + A3(0, 0, -.3); flug = lambda q: 0
    st = Haltung(); st.h = A3(0, .9, 0); st.hd = A3(-24, 0, 0); st.r = A3(-8, 0, 0); st.k = A3(0, .2, .5); st.kf = .8; st.kd = A3(-10, 0, 0); st.maul = 16; st.fluegel(-28, -10, 12, 0, 1, 18, -12); st.fuss('F', (0, .15, .35), 40, 35, 1); st.fuss('H', (0, -.45, -.75), 62, 30, 1); st.s = A3(-8, 0, -1, 0); st.s2 = A3(0, 0); st.wind = 4
    ob = Haltung(); ob.h = A3(0, 3.3, 0); ob.hd = A3(-4, 0, 0); ob.kf = 1; ob.k = A3(0, -.25, .35); ob.kd = A3(16, 0, 0); ob.maul = 26; ob.fluegel(52, -4, 0, .10, 1, 0, 6); ob.fuss('F', (.1, .55, .75), -18, -26, 1); ob.fuss('H', (.05, .45, .35), 24, 20, 1); ob.s = A3(8, 0, 1, 0); ob.wind = 4
    ab = Haltung(); ab.h = A3(0, 1.6, .1); ab.hd = A3(13, 0, 0); ab.r = A3(6, 0, 0); ab.kf = 1; ab.k = A3(0, -.5, .3); ab.kd = A3(24, 0, 0); ab.maul = 42; ab.fluegel(64, 10, 0, .12, 1, -8, 8); ab.fuss('F', (.2, .15, .95), -10, -22, 1); ab.fuss('H', (.1, .15, .55), 10, 6, 1); ab.s = A3(18, 0, 2, 0); ab.wind = 3
    u = gestampft(1.25); u.fluegel(34, 6, 0, .12, 1, -14, -8); h = folge(t, (0, steh()), (.52, d, 'a'), (.74, d), (.92, st, 1.8), (1.32, ob, 'a'), (1.62, ab, 1.5), (1.80, u, 'l'), (2.05, u), (2.7, steh())); h.h = h.h + A3(0, .09 * ruck(t, 1.8, 4, 6), 0); return h


def chargewind(t):
    """Scharrt mit der rechten Pranke, senkt die Hörner."""
    h = steh(); h.h = A3(0, -.30, -.62); h.hd = A3(4, 0, 0); h.r = A3(5, 0, 0); h.k = A3(0, -1.75, -.05); h.kf = .3; h.kd = A3(30, 0, 0); h.hals = A3(24, 0); h.maul = 14; h.s = A3(8, 0, 1.0, 0); h.s2 = A3(1.5, 0); h.fluegel(52, 26, 0, .80, .3, -24, 5); h.brust = .12; h.lid = .3; g = folge(t, (0, steh()), (.42, h, 'a'), (1.2, h)); p = max(0, t - .30) / .45
    if 0 < p < 2: u = p % 1; g.f['FR'] = A3(-.05, .55 * sin(pi * min(1, u / .55)) if u < .55 else .02, .45 - .2 + (.55 * u / .55 if u < .55 else .55 - 1.25 * (u - .55) / .45), 22 * sin(pi * u), 14)
    g.kd = g.kd + A3(0, 6 * sin(t * 2.4 * TAU), 5 * sin(t * 2.4 * TAU)) * weich((t - .3) / .2); return g


def spearcast(t):
    """Schwanz biegt sich wie bei einem Skorpion über den Rücken und schleudert (0,96)."""
    a = steh(); a.h = A3(0, -.40, .10); a.hd = A3(7, 0, 0); a.r = A3(3, 0, 0); a.s = A3(66, 0, 15.5, 0); a.s2 = A3(19, 0); a.k = A3(0, -.95, .15); a.kd = A3(8, 0, 0); a.hals = A3(12, 0); a.maul = 14; a.fluegel(36, 34, 0, .75, .3, -18, 0)
    b = a.kopie(); b.h = A3(0, -.55, .55); b.hd = A3(13, 0, 0); b.s = A3(84, 0, 17, 0); b.s2 = A3(4, 0); b.straff = 2.4; b.maul = 36; b.k = A3(0, -1.5, .5); b.kd = A3(12, 0, 0)
    return folge(t, (0, steh()), (.62, a, 'a'), (.80, a), (.92, b, 1.8), (1.16, b), (1.6, a.zu(steh(), .6)), (2.1, a.zu(steh(), .9)), (2.7, steh()))


def kugel(st=1.0):
    """Eingerollt: Kopf an die Brust, Flügel als Schale darüber, Schwanz herum."""
    h = steh(); h.h = A3(0, -1.28, .05) * st; h.hd = A3(6, 0, 0) * st; h.r = A3(16, 0, 0) * st; h.k = A3(.45, -3.35, -1.30) * st; h.kf = .2; h.kd = A3(26, 62, 12) * st; h.hals = A3(32, 16) * st; h.maul = 0; h.lid = st; h.s = A3(-2, -46, .4, -17) * st; h.s2 = A3(.2, -21) * st; h.eng = .6 - .34 * st; h.fluegel(58, -14, 0, .74, 3.0, -46, -12); h.f['FL'] = A3(.22, 0, -.15, 0, 0) * st; h.f['FR'] = A3(-.22, 0, -.15, 0, 0) * st; h.f['HL'] = A3(.25, 0, .55, 0, 0) * st; h.f['HR'] = A3(-.25, 0, .55, 0, 0) * st; return h


def shell(t):
    a = aufgebaeumt(.55); a.fluegel(60, -6, 0, .05, 1, 4, 0); a.maul = 40; k = kugel(); h = folge(t, (0, steh()), (.42, a, 'a'), (.60, a), (1.08, k, 'w'), (5.4, k)); z = bogen(t, (1.2, 0), (2.0, .35), (4.4, 1), (4.9, 1.6), (5.4, 1.8)); h.h = h.h + A3(.012 * zittern(t, 1, 9), .035 * sin(t * 1.25 * TAU) + .012 * zittern(t + .3, 1, 11), 0) * z; h.brust += .05 * z * (1 + sin(t * 1.25 * TAU))
    for s in 'LR': h.w[s][0] += z * 2.4 * sin(t * 1.25 * TAU); h.w[s][6] += z * zittern(t, 2.5, 10)
    return h


def shellburst(t):
    a = aufgebaeumt(1.05); a.fluegel(66, -14, 0, 0, 1, 8, 0); a.maul = 52; a.k = A3(0, 1.4, -1.2); a.kd = A3(-14, 0, 0); a.lid = .4; b = a.kopie(); b.fluegel(20, 6, 0, .02, 1, -6, -8); b.k = A3(0, 1.0, -.5); b.kd = A3(4, 0, 0); h = folge(t, (0, kugel()), (.16, kugel(1.04)), (.42, a, 'a'), (.72, a), (.98, b, 1.6), (1.25, b), (1.6, gestampft(.7), 1.6), (2.2, steh())); z = bogen(t, (.3, 0), (.42, 1), (1.1, 1), (1.3, 0)); h.kd = h.kd + A3(zittern(t, 2.4), zittern(t + .3, 1.8, 9), 0) * z; h.zunge = A3(zittern(t, 10), zittern(t + 1, 8)) * z; return h


# ================================================================ Treffer, Benommen, Tod
def hit(t):
    a = steh(); a.h = A3(-.10, -.14, -.20); a.hd = A3(-3, 5, -4); a.r = A3(-5, 9, -6); a.k = A3(-.45, .20, -.55); a.kd = A3(-12, -24, -16); a.hals = A3(-8, -9); a.maul = 26; a.lid = 1; a.s = A3(4, 9, 1, 2); a.fluegel(56, 6, 0, .58, .6, -20, 6); return folge(t, (0, steh()), (.12, a, 'a'), (.6, steh()))


def stagger(t):
    """Benommen: sackt weg, taumelt, Kopf pendelt am Boden, stemmt sich ab 3,3 wieder hoch."""
    p = max(0, t - .4); h0 = steh(); h0.h = A3(.35, -.40, -.2); h0.hd = A3(-4, 7, -9); h0.r = A3(-4, 10, -9); h0.k = A3(-.7, .2, -.5); h0.kd = A3(-18, -20, -24); h0.maul = 36; h0.lid = .9; h0.fluegel(44, 0, 0, .30, .9, -10, 6)
    def lieg(u): h = steh(); w = sin(u * .62 * TAU); h.h = A3(.10 * w, -1.06 + .03 * sin(u * 1.1 * TAU), .0); h.hd = A3(4, 0, 4 * w); h.r = A3(6, 5 * w, 5 * w); h.k = A3(.62 * w, -3.10 + .18 * abs(w), .25); h.kf = .2; h.kd = A3(24, 16 * w, 20 * sin(u * .62 * TAU - .5)); h.hals = A3(30, 6 * w); h.maul = 17 + 4 * sin(u * 1.2 * TAU); h.zunge = A3(16, 14 * w); h.lid = .72 + .28 * sin(u * 1.3 * TAU); h.s = A3(-4, 6 * w, -.6, 2 * w); h.s2 = A3(1.2, 2 * w); h.fluegel(4 + 3 * w, 14, 0, .34, .85, -10, 2); h.fluegel(hoch=9 - 3 * w, falt=.45, seite='R'); h.brust = .05 * (1 + sin(u * 1.2 * TAU)); h.f['FL'] = A3(.42, 0, .55, 0, 0); h.f['FR'] = A3(-.55, 0, .30, 0, 0); h.f['HL'] = A3(.3, 0, .35, 0, 0); h.f['HR'] = A3(-.3, 0, .2, 0, 0); return h
    sch = zurueck(.4); sch.maul = 22; h = folge(t, (0, steh()), (.26, h0, 'a'), (.78, lambda u: lieg(u - .4), 1.6), (3.25, lambda u: lieg(u - .4), 'l'), (3.62, sch), (4.0, steh())); z = bogen(t, (3.3, 0), (3.45, 1), (3.7, .6), (3.9, 0)); h.kd = h.kd + A3(0, 16, 14) * z * sin(t * 4 * TAU); h.h = h.h + A3(0, .06 * ruck(t, .78, 4, 6), 0); return h


def rebirth(t):
    """Bricht zusammen, windet sich, rollt sich ein (ab 3,4 still): Ausgang der Verwandlung."""
    a = aufgebaeumt(.8); a.maul = 50; a.kd = A3(-26, 14, 10); a.fluegel(58, -6, 0, .1, 1, 6, 0); l = kugel(.72); l.k = A3(-.4, -2.9, .1); l.kd = A3(20, -14, -20); l.maul = 30; l.fluegel(14, 0, 0, .28, .9, -14, 4); l.hd = A3(4, 0, 8); m = kugel(.8); m.k = A3(.25, -2.1, -.4); m.kd = A3(-14, 24, 16); m.maul = 40; m.fluegel(34, -10, 0, .3, .9, -14, 6)
    h = folge(t, (0, steh()), (.5, a, 'a'), (.85, a), (1.35, l, 1.7), (1.75, l), (2.25, m, 'w'), (3.4, kugel(), 'w'), (4.2, kugel())); z = bogen(t, (.4, 0), (.6, 1), (2.6, 1), (3.4, .25), (4.2, .5)); h.kd = h.kd + A3(zittern(t, 2), zittern(t + .3, 2, 8), 0) * z; h.h = h.h + A3(.01, .02, 0) * zittern(t, z, 10) + A3(0, .08 * ruck(t, 1.35, 4, 6), 0); return h


def death(t):
    a = aufgebaeumt(.7); a.maul = 48; a.kd = A3(-30, 20, 14); a.fluegel(56, -4, 0, .12, 1, 6, 0); l = kugel(.75); l.h = A3(.25, -1.52, .1); l.hd = A3(2, 0, -20); l.r = A3(4, 0, -10); l.k = A3(1.15, -4.05, .65); l.kd = A3(6, 22, -58); l.maul = 24; l.lid = 1; l.fluegel(2, 10, 0, .22, .95, -8, 2); l.fluegel(hoch=-26, zurueck=26, falt=.40, bieg=6, seite='R'); l.s = A3(-10, 18, -.6, 4); l.s2 = A3(1, 5); l.zunge = A3(14, 16)
    h = folge(t, (0, steh()), (.45, a, 'a'), (.75, a), (1.5, l, 1.8), (2.8, l)); h.h = h.h + A3(0, .10 * ruck(t, 1.5, 4, 6), 0); return h


# ================================================================ Neue Angriffe des Lavadrachen (Rate 1,0)
def tailspear(t):
    """Springt herum, reißt den Schwanz hoch, rammt die Klinge 4–5 m vor sich senkrecht in den Boden (1,1), steckt fest, reißt sie heraus und springt zurück."""
    def gewendet(yaw, tief=.6):
        h = geduckt(tief); h.am = {q: 1.0 for q in h.am}; h.dreh = yaw; h.achse = -.2
        for q in h.f: h.f[q] = A3(0, -h.h[1], 0, 0, 0)
        h.k = A3(1.55, -.15, -1.75); h.kd = A3(8, 112, -12); h.hals = A3(0, 26); h.r = A3(0, 16, 0); h.maul = 20; h.fluegel(54, 14, 0, .55, .7, -20, 2); return h
    a = gewendet(180); a.s = A3(66, 0, 5, 0); a.s2 = A3(-6, 0); a.hd = A3(5, 0, 0); b = gewendet(180, .9); b.s = A3(58, 0, -20, 0); b.s2 = A3(-19, 0); b.h = b.h + A3(0, .1, -.35); b.maul = 42; b.straff = 3.2; b.fluegel(70, 0, 0, .2, 1, 0, 6); r = gewendet(180, .5); r.s = A3(44, 0, -12, 0); r.s2 = A3(-14, 0); r.h = r.h + A3(0, 0, .45); r.maul = 30; m = gewendet(90, -.35); m.s = A3(30, -14, 5, -4); m.fluegel(66, 0, 0, .2, 1, 0, 0); mz = gewendet(270, -.35); mz.s = A3(26, -14, 1, -4); mz.fluegel(66, 0, 0, .2, 1, 0, 0); e = steh(); e.dreh = 360.0; e.achse = -.2
    h = folge(t, (0, steh()), (.14, geduckt(.6)), (.36, m, 'l'), (.58, a, 'a'), (.88, a), (1.02, b, 1.6), (1.42, b), (1.60, r, 1.5), (1.72, r), (1.92, mz, 'l'), (2.2, e, 'a')); z = bogen(t, (1.1, 0), (1.14, 1), (1.45, 1), (1.6, 0)); h.r = h.r + A3(0, 5 * sin(t * 6 * TAU), 0) * z; h.h = h.h + A3(0, .06 * ruck(t, 1.1, 5, 6), 0); return h


def lavavomit(t):
    """Kopf hoch, drei Würgewellen laufen den Hals hinauf, dann ergießt sich die Lava im Bogen (1,0–2,2)."""
    a = aufgebaeumt(.42); a.k = A3(0, 1.0, -.9); a.kd = A3(-34, 0, 0); a.maul = 20; a.brust = .26; b = gespien(); b.k = A3(0, .35, .85); b.kd = A3(-20, 0, 0); b.maul = 50; c = gespien(); c.k = A3(0, -.55, 1.25); c.kd = A3(4, 0, 0); c.maul = 48
    h = folge(t, (0, steh()), (.55, a, 'a'), (.84, a), (1.0, b, 's'), (1.6, b.zu(c, .5), 'l'), (2.2, c, 'l'), (2.6, steh())); w = bogen(t, (.4, 0), (.6, 1), (2.0, 1), (2.25, 0)); u = sin(t * 2.6 * TAU); h.kehle += .13 * w * max(0, u); h.k = h.k + A3(0, .13 * u, .10 * u) * w; h.brust += .06 * w * sin(t * 2.6 * TAU + 1.5); h.r = h.r + A3(3.2 * u, 0, 0) * w; return feuerzittern(h, t, bogen(t, (.95, 0), (1.05, .8), (2.15, .8), (2.3, 0)))


def inhale(t):
    """Sog 0,8–2,6: Maul weit auf, alles zieht nach vorn; Biss bei 2,8."""
    s = gespien(); s.h = A3(0, -.50, .05); s.k = A3(0, -1.55, .35); s.kd = A3(4, 0, 0); s.maul = 54; s.brust = .10; s.kehle = .05; s.fluegel(44, -14, 0, .22, .95, 10, -10); v = s.kopie(); v.brust = .36; v.kehle = .26; v.k = A3(0, -1.35, -.25); v.h = A3(0, -.42, -.4); z = zurueck(1.1); z.brust = .3; z.maul = 50
    h = folge(t, (0, steh()), (.55, zurueck(.6), 'a'), (.8, s), (2.5, v, 'l'), (2.64, z), (2.80, zugebissen(), 's'), (2.95, zugebissen()), (3.2, steh())); q = bogen(t, (.75, 0), (.95, 1), (2.45, 1.2), (2.6, 0)); h.zunge = A3(-10 + 6 * sin(t * 8 * TAU), 5 * sin(t * 6 * TAU)) * q; h.kd = h.kd + A3(zittern(t, 1.2, 9), zittern(t + .3, 1.2, 7), 0) * q
    for x in 'LR': h.w[x][6] += q * (-8 + 4 * sin(t * 5 * TAU))
    return h


def ringbreath(t):
    """Auf den Hinterbeinen, Kopf nach vorn unten, Strahl 0,9–3,3; gedreht wird im Spiel."""
    a = aufgebaeumt(1.0); a.k = A3(0, 1.4, -1.5); a.brust = .34; a.kehle = .22; a.kd = A3(-10, 0, 0); b = aufgebaeumt(.95); b.k = A3(0, .55, .10); b.kd = A3(26, 0, 0); b.maul = 46; b.kehle = .15; b.fluegel(40, 4, 0, .08, 1, -4, 0); h = folge(t, (0, steh()), (.5, a, 'a'), (.76, a), (.9, b, 's'), (3.3, b, 'l'), (3.6, steh())); z = bogen(t, (.85, 0), (.95, 1), (3.25, 1), (3.35, 0)); schritt_ = sin(t * 2.5 * TAU)
    for s, sg in (('L', 1), ('R', -1)): h.f['H' + s] = h.f['H' + s] + A3(0, max(0, sg * schritt_) * .30, 0, 0, 0) * z; h.w[s][0] += z * 14 * sin(t * 1.25 * TAU); h.w[s][3] += z * .10 * max(0, sin(t * 1.25 * TAU + 1.2))
    h.h = h.h + A3(.08 * schritt_, .03 * abs(schritt_), 0) * z; h.s[1] += z * 14; h.s2[1] += z * 7; return feuerzittern(h, t, z)


def divelava(t):
    """Stößt sich ab und taucht kopfüber in die Lava."""
    d = geduckt(1.0); s = Haltung(); s.h = A3(0, 1.9, .3); s.hd = A3(-18, 0, 0); s.k = A3(0, .2, .5); s.kf = 1; s.maul = 20; s.fluegel(-10, 20, 0, .2, 1, 10, -8); s.fuss('F', (0, .3, -.1), 40, 30, 1); s.fuss('H', (0, -.5, -.6), 60, 30, 1); s.s = A3(-6, 0, 0, 0); s.wind = 5
    k = Haltung(); k.h = A3(0, 1.0, 1.2); k.hd = A3(58, 0, 0); k.r = A3(10, 0, 0); k.k = A3(0, -3.4, .1); k.kf = 1; k.kd = A3(76, 0, 0); k.hals = A3(18, 0); k.fluegel(30, 60, 0, .86, .1, -10, 0); k.fuss('F', (0, .5, -.5), 60, 30, 1); k.fuss('H', (0, -.3, -.7), 70, 30, 1); k.s = A3(14, 0, 2, 0); k.wind = 8; e = k.kopie(); e.h = A3(0, -7.2, 2.6); e.hd = A3(80, 0, 0); e.k = A3(0, -3.6, -1.2); e.kd = A3(92, 0, 0); e.s = A3(4, 0, 0, 0); return mitfrei(folge(t, (0, steh()), (.32, d, 'a'), (.62, s, 1.6), (.95, k, 'w'), (1.5, e, 1.6)), 9 * weich((t - .5) / .3))


def emergelava(t):
    """Bricht senkrecht aus der Lava (0,7), Schwingen reißen auf, landet schwer."""
    u = Haltung(); u.h = A3(0, -7.5, -.8); u.hd = A3(-76, 0, 0); u.k = A3(0, .4, -2.4); u.kf = 1; u.kd = A3(-58, 0, 0); u.fluegel(30, 58, 0, .88, .1, -10, 0); u.fuss('F', (0, .2, -.3), 40, 30, 1); u.fuss('H', (0, -.4, -.7), 70, 30, 1); u.maul = 10; u.wind = 6
    o = aufgebaeumt(1.05); o.h = A3(0, 2.2, -.3); o.hd = A3(-52, 0, 0); o.kf = 1; o.k = A3(0, .9, -1.9); o.kd = A3(-24, 0, 0); o.maul = 50; o.fluegel(48, -10, 0, 0, 1, 10, 10); o.fuss('H', (0, -.35, -.4), 55, 30, 1); g = gestampft(1.1); h = folge(t, (0, u), (.30, u), (.72, o, 1.4), (.98, o), (1.28, g, 1.8), (1.42, g), (1.8, steh())); h.h = h.h + A3(0, .08 * ruck(t, 1.28, 4, 6), 0); return mitfrei(h, 9 * (1 - weich((t - .75) / .3)))


def cataclysm(t):
    """Richtet sich ganz auf, der Brustkern pulst, drei Schläge: 1,8, 2,8, 3,8."""
    a = aufgebaeumt(1.15); a.brust = .42; a.kehle = .2; a.maul = 34; a.k = A3(0, 1.75, -1.9); a.kd = A3(-24, 0, 0); a.fluegel(62, -16, 0, 0, 1, 10, 0); a.f['FL'] = A3(.75, 1.5, .1, -10, -30); a.f['FR'] = A3(-.75, 1.5, .1, -10, -30); g = gestampft(1.2); g.maul = 46; g.fluegel(6, 6, 0, .05, 1, -14, -12); h = folge(t, (0, steh()), (.2, geduckt(.8)), (.95, a, 'a'), (1.60, a), (1.80, g, 's'), (1.98, g), (2.42, a, 'a'), (2.62, a), (2.80, g, 's'), (2.98, g), (3.42, a, 'a'), (3.60, a), (3.80, g, 's'), (4.25, g), (5.0, steh())); p = bogen(t, (.6, 0), (1.0, 1), (3.6, 1), (4.2, 0)); h.brust += .07 * p * max(0, sin(t * 2.2 * TAU)); h.h = h.h + A3(0, .09, 0) * sum(ruck(t, z, 4, 6) for z in (1.8, 2.8, 3.8)); h.kd = h.kd + A3(zittern(t, 1.8), zittern(t + .3, 1.4), 0) * p; return h


def heben(h, y): h.h = h.h + A3(0, y, 0); h.k = h.k + A3(0, y * (1 - h.kf), 0); return h
def mitfrei(h, f): h.frei = max(h.frei, f); return h


# ================================================================ Fliegen
def schlag(p, st=1.0, hoch=1.0):
    """Ein Flügelschlag, p 0..1: Abschlag 0–0,42 schnell und gestreckt, Aufschlag 0,42–1 gefaltet, das Handgelenk führt. -> Flügelwerte und Körperhub"""
    p %= 1; ab = p < .42
    if ab: u = p / .42; hub = cos(pi * u)                     # 1 oben … -1 unten
    else: u = (p - .42) / .58; hub = -cos(pi * u)
    q = lambda *k: bogen_s(p, k); ho = 8 + 41 * hub * st; zu = q((0, -4), (.18, -12), (.42, -14), (.62, 8), (.85, 6)); dr = q((0, 0), (.20, 14), (.42, 5), (.60, -16), (.85, -8)); fa = q((0, .05), (.10, .0), (.40, .02), (.58, .36), (.74, .42), (.92, .14)); ne = q((0, 2), (.2, 13), (.42, 4), (.62, -14), (.85, -4)); koerper = -cos(TAU * (p - .06)) if ab else -cos(TAU * (p - .06)); return ho * hoch, zu * st, dr * st, fa * st, ne * st, koerper


def bogen_s(p, k):
    """Geschlossene weiche Kurve durch Stützpunkte (Phase, Wert)."""
    k = list(k); a = [(k[-1][0] - 1, k[-1][1])] + k + [(k[0][0] + 1, k[0][1])]
    for (x, u), (y, v) in zip(a, a[1:]):
        if x <= p <= y: return u + (v - u) * weich((p - x) / (y - x))
    return a[-1][1]


def flug(p, st=1.0, neig=0.0, wind=6.0, kopf=0.0, hub=.34):
    """Reiseflug: Rumpf fast waagerecht, Beine nach hinten angelegt, Kopf ruhig im Raum, Schwanz läuft als Welle nach."""
    ho, zu, dr, fa, ne, kb = schlag(p, st); w = TAU * p; h = Haltung(); y = hub * st * sin(w - 2.35); h.h = A3(0, .25 + y, -.06 * st * sin(w)); h.hd = A3(2 + neig + 4.6 * st * sin(w - .55), 0, 0); h.r = A3(-7.5 * st * sin(w - .15) - 2, 0, 0); h.kf = .32; h.k = A3(0, -.62 - .5 * kopf, 1.02); h.kd = A3(5 + kopf * 8 + 1.6 * st * sin(w - .9), 0, 0); h.hals = A3(20 + 5 * st * sin(w), 0); h.maul = 6
    h.s = A3(-1 - 6.5 * st * sin(w - .7), 0, -2.4 * st * sin(w - 1.5), 0); h.s2 = A3(-5.2 * st * sin(w - 2.6), 0); h.wind = wind; h.frei = 9; h.brust = .05 * st * (1 + sin(w - .3)); bein = 2.0 * st * sin(w - 1.1)
    h.fuss('F', (-.12, .92, -.55), 78 + 2 * bein, 34, 1); h.fuss('H', (-.18, .78, -1.75), 104 + 2 * bein, 26, 1); h.fluegel(ho, zu, dr, fa, 1 - .25 * fa, ne, 0); return h


def fly(t, D=2.5): p = 2 * t / D; h = flug(p % 1); w = TAU * t / D; h.kd = h.kd + A3(0, 5 * sin(w), 2 * sin(w)); h.s[1] = 5 * sin(w); h.s2[1] = 4 * sin(w - 1); h.lid = max(.12, blinzeln(t, 1.6)); h.hd = h.hd + A3(0, 0, 2.2 * sin(w)); return h


def gleiten(t, D=1.5):
    w = TAU * t / D; h = flug(.10, 0); h.h = A3(0, .25 + .05 * sin(w), 0); h.hd = A3(3 + .8 * sin(w), 0, 1.0 * sin(w)); h.wind = 9; h.fluegel(11 + 1.6 * sin(w), 5, 2, .03, 1, 1.5, 6)
    for s, o in (('L', 0), ('R', 1.4)): h.w[s] = h.w[s] + A3(1.2 * sin(w + o), 0, 2 * sin(2 * w + o), 0, 0, 0, 3.2 * sin(3 * w + o) + 1.6 * sin(5 * w + o))
    h.s = A3(-2 + 1.6 * sin(w), 2.2 * sin(w + .8), -.5, 1.0 * sin(w)); h.s2 = A3(1.2 * sin(w - 1.2), 2.0 * sin(w - .8)); h.k = h.k + A3(0, .03 * sin(w - .6), 0); return h


def kurve(sg):
    def f(t, D=1.2): p = t / D; h = flug(p, .72, 0); h.hd = h.hd + A3(0, 0, -34 * sg); h.r = h.r + A3(-5, 9 * sg, -8 * sg); h.k = h.k + A3(.75 * sg, .15, -.25); h.kd = h.kd + A3(0, 26 * sg, -12 * sg); h.hals = h.hals + A3(0, 12 * sg); h.s[1] = 13 * sg; h.s[3] = 2.4 * sg; h.s2[1] = 4 * sg; a, b = ('L', 'R') if sg > 0 else ('R', 'L'); h.w[a] = h.w[a] + A3(-6, 5, 0, .10, 0, 0, 0); h.w[b] = h.w[b] + A3(5, -4, 0, -.02, 0, 0, 0); return h
    return f


def schweben(p, st=1.0):
    """Auf der Stelle: aufgerichtet, weite Schläge nach vorn, Hinterbeine hängen und federn."""
    ho, zu, dr, fa, ne, kb = schlag(p, 1.05 * st); w = TAU * p; h = Haltung(); h.h = A3(0, .35 + .42 * st * sin(w - 2.3), -.18 * st * sin(w - .5)); h.hd = A3(-40 + 5 * st * sin(w - .5), 0, 0); h.r = A3(-7 - 7 * st * sin(w - .1), 0, 0); h.kf = .30; h.k = A3(0, 1.35, -1.30); h.kd = A3(11 + 2 * sin(w - .8), 0, 0); h.hals = A3(2 + 4 * st * sin(w), 0); h.maul = 8; h.s = A3(-26 - 6 * st * sin(w - .7), 0, -1.2 - 3 * st * sin(w - 1.5), 0); h.s2 = A3(5 - 5.5 * st * sin(w - 2.6), 0); h.frei = 9; h.wind = .6; h.brust = .06 * (1 + sin(w - .3)); b = 5 * st * sin(w - 1.2)
    h.fuss('F', (-.02, .60 + .05 * sin(w - 1), -.12), 58 + b, 42, 1); h.fuss('H', (-.05, -.10 + .06 * sin(w - 1.3), .10), 46 + b, 34, 1); h.fluegel(ho + 6, zu - 14, dr, fa, 1 - .25 * fa, ne + 24, 0); return h


def hover(t, D=1.6): w = TAU * t / D; h = schweben(t / D); h.kd = h.kd + A3(0, 4 * sin(w), 0); h.s[1] = 4 * sin(w); return h


def absturz(steil=80, tief=0.0):
    """Sturz mit angelegten Schwingen."""
    h = Haltung(); h.hd = A3(steil, 0, 0); h.h = A3(0, .3 + tief, 0); h.kf = 1; r = B.RX(steil) @ A3(0, 1.0, 3.5) ; z0 = A3(0, 2.38, -1.45) + B.RX(steil) @ A3(0, .55, 5.1); h.k = z0 - (A3(0, 4.70, 3.06) if not RUHE['phoenix'] else RUHE['kopf']); h.kd = A3(steil + 6, 0, 0); h.hals = A3(16, 0); h.fluegel(16, 62, 0, .80, .1, -4, 2); h.fuss('F', (-.12, .92, -.55), 78, 34, 1); h.fuss('H', (-.18, .78, -1.75), 104, 26, 1); h.s = A3(0, 0, 0, 0); h.s2 = A3(0, 0); h.maul = 16; h.wind = 16; h.frei = 9; h.lid = .4; return h


def skyfall(t):
    """Steigt mit zwei Schlägen (bis 1,2), kippt über, stürzt ab 2,1, schlägt auf (2,40), steht."""
    auf = lambda u: _steig(u / .62); hoch = schweben(.0, 0); hoch.fluegel(66, -8, 0, .05, 1, 14, 0); hoch.hd = A3(-54, 0, 0); hoch.k = A3(0, 1.5, -2.4); hoch.maul = 44; hoch.kd = A3(-20, 0, 0); kipp = absturz(20); kipp.fluegel(50, 20, 0, .4, .6, -4, 4); u = gestampft(1.35); u.fluegel(44, 4, 0, .1, 1, -10, -8); s = absturz(66); s.frei = 9
    h = folge(t, (0, auf), (1.12, auf, 'l'), (1.42, hoch, 'a'), (1.66, hoch), (2.05, kipp), (2.22, s, 'w'), (2.40, u, 's'), (2.72, u), (3.6, steh())); h.h = h.h + A3(0, .12 * ruck(t, 2.40, 4, 5), 0); h.frei = 9 * (1 - weich((t - 2.2) / .16)); return h


def _steig(p): h = schweben(p % 1, 1.1); h.hd = h.hd + A3(-8, 0, 0); h.wind = 3; return h


def land(t):
    """Kommt mit Bremsschlägen herunter, Füße 0,95, geht in die Knie."""
    f = lambda u: _brems(u); u = gestampft(1.0); u.fluegel(52, 0, 0, .10, 1, 2, -4); u.maul = 20; u.k = A3(0, -.55, .1); h = folge(t, (0, f), (.70, f, 'l'), (.95, u, 1.3), (1.12, u), (1.7, steh())); h.h = h.h + A3(0, .08 * ruck(t, .95, 4, 6), 0); h.frei = 9 * (1 - weich((t - .5) / .4)); return h


def _brems(t): h = schweben((t / .62) % 1, 1.1); heben(h, 2.2 * (1 - weich(t / .95))); h.fuss('H', (.1, .05, .55), -10, -14, 1); h.fuss('F', (.1, .35, .55), 10, -10, 1); return h


# ================================================================ Listen
LAVA = dict(Idle=(idle, 6, 1), Walk=(walk, 1.15, 1), Move=(move, .9, 1), Attack=(attack, 1.7, 0), Leap=(leap, 2.7, 0), Volley=(volley, 2.4, 0), Roar=(roar, 2.2, 0), Breath=(breath, 4.3, 0), Hit=(hit, .6, 0), Death=(death, 2.8, 0), Bite=(bite, 1.35, 0), Combo=(combo, 3.3, 0), TailSwipe=(schwanzfeger, 2.1, 0), WingGust=(winggust, 2.6, 0), Stomp=(stomp, 1.9, 0), ChargeWind=(chargewind, 1.2, 0), Charge=(charge, .64, 1), BreathSweep=(breathsweep, 3.6, 0), Rebirth=(rebirth, 4.2, 0), Stagger=(stagger, 4.0, 0), Cleave=(cleave, 4.9, 0), SpearCast=(spearcast, 2.7, 0), Shell=(shell, 5.4, 0), ShellBurst=(shellburst, 2.2, 0),
            TailSpear=(tailspear, 2.2, 0), LavaVomit=(lavavomit, 2.6, 0), Inhale=(inhale, 3.2, 0), RingBreath=(ringbreath, 3.6, 0), DiveLava=(divelava, 1.5, 0), EmergeLava=(emergelava, 1.8, 0), Cataclysm=(cataclysm, 5.0, 0), Fly=(fly, 2.5, 1), Hover=(hover, 1.6, 1), FlyTurnL=(kurve(1), 1.2, 1), FlyTurnR=(kurve(-1), 1.2, 1), Glide=(gleiten, 1.5, 1), SkyFall=(skyfall, 3.6, 0), Land=(land, 1.7, 0))
# ================================================================ Phönix: Boden
def stolz(ph=0):
    """Grundhaltung des Phönix: Hals im stolzen Bogen, Schwingen halb gespreizt wie ein Mantel, Schweif schwebt hinter ihm."""
    h = Haltung(); h.fluegel(38, -20, 0, .30, .95, -20, 4); h.hw = A3(-10, -8, -.30, 0); h.k = A3(0, -.42, -.04); h.hals = A3(24, 0); h.s = A3(4, 0, .4, 0); h.s2 = A3(.8, 0); h.maul = 2; h.x['PlumeC1'] = A3(4, 0, 0); return h


def krone_auf(h, k):
    """Federkrone und Wangenfedern aufstellen (Drohen, Schreien)."""
    h.x['PlumeC1'] = A3(4 + 30 * k, 0, 0); h.x['PlumeC2'] = A3(16 * k, 0, 0); h.x['PlumeDL'] = A3(0, 24 * k, 16 * k); h.x['PlumeDR'] = A3(0, -24 * k, -16 * k); return h


def ph_idle(t):
    w = TAU * t / 6; h = stolz(); atem(h, sin(2 * w), 1.0); h.h = h.h + A3(.05 * sin(w), 0, .02 * cos(w)); h.hd = h.hd + A3(0, 1.2 * sin(w + .5), 1.2 * sin(w)); q = bogen(t, (.6, 0), (.78, 1), (1.9, 1), (2.08, -1), (3.1, -1), (3.3, .2), (4.6, .2), (4.8, 0)); h.kd = A3(2 + 2 * sin(2 * w), 20 * q, 9 * q); h.k = h.k + A3(.16 * q, .05 * sin(2 * w), 0); h.lid = max(.06, blinzeln(t, .70, 2.0, 4.72)); h.maul = 2 + 1.5 * sin(2 * w)
    p = bogen(t, (3.4, 0), (3.75, 1), (4.05, .35), (4.3, .8), (5.1, 0)); krone_auf(h, .10 + .9 * p + .06 * sin(2 * w)); h.s[1] = 7 * sin(w - .5); h.s[3] = 1.2 * sin(w - 1); h.s2 = A3(.8 + .5 * sin(2 * w), 2.2 * sin(w - 1.4))
    for s, sg in (('L', 1), ('R', -1)): h.w[s] = h.w[s] + A3(14 * p + 1.2 * sin(w + sg), -4 * p, 0, -.26 * p, .4 * p, 0, 0)
    return h


def ph_gang(f0):
    def f(t): h = f0(t); d = stolz(); h.fluegel(falt=.62); h.hw = d.hw; h.k = h.k + A3(0, .10, -.12); h.s = h.s + A3(5, 0, 1.4, 0); h.s2 = h.s2 * .5; krone_auf(h, .15); return h
    return f


def ph_roar(t):
    """Schrei am Boden."""
    h = roar(t); return krone_auf(h, bogen(t, (.2, 0), (.6, 1), (1.7, 1), (2.2, 0)))


def ph_kokon(st=1.0):
    """Zusammengerollt wie im Ei: letztes Bild des Lavadrachen, erstes des Phönix."""
    h = kugel(st); h.k = A3(.35, -3.55, -.95) * st; h.fluegel(52, -8, 0, .78, 2.2, -40, -10); h.hw = A3(10, 0, .1, 0); return h


# ================================================================ Phönix: Luft
def ph_schlag(p, st=1.0):
    """Etwas weicher und weiter ausholend als beim Lavadrachen."""
    ho, zu, dr, fa, ne, kb = schlag(p, st * 1.04); return ho + 2, zu, dr * 1.1, fa * .92, ne, kb


def ph_flug(p, st=1.0, neig=0.0, wind=6.0, kopf=0.0):
    h = flug(p, st, neig, wind, kopf, hub=.30); ho, zu, dr, fa, ne, kb = ph_schlag(p, st); h.fluegel(ho, zu, dr, fa, 1 - .2 * fa, ne, 0); h.hw = A3(-3, 6, 0, .18); d = RUHE['kopf'] - A3(0, 4.70, 3.06); h.k = h.k - A3(0, d[1] * .62, d[2] * 1.0); h.hals = h.hals + A3(4, 0); bein = 2.0 * st * sin(TAU * p - 1.1); h.fuss('F', (-.22, 1.20, -.95), 104 + 2 * bein, 52, 1); h.fuss('H', (-.22, 1.42, -2.05), 122 + 2 * bein, 44, 1); return krone_auf(h, .12)


def ph_fly(t, D=2.5):
    p = 2 * t / D; h = ph_flug(p % 1); w = TAU * t / D; h.kd = h.kd + A3(0, 5 * sin(w), 2 * sin(w)); h.s[1] = 6 * sin(w); h.s2[1] = 3 * sin(w - 1); h.hd = h.hd + A3(0, 0, 2.4 * sin(w)); h.lid = max(.08, blinzeln(t, 1.6)); return h


def ph_gleiten(t, D=1.5):
    w = TAU * t / D; h = ph_flug(.10, 0); h.h = A3(0, .25 + .06 * sin(w), 0); h.hd = A3(3 + .9 * sin(w), 0, 1.2 * sin(w)); h.wind = 9; h.fluegel(13 + 1.8 * sin(w), 4, 2, .02, 1, 1.5, 6); h.hw = A3(-2, 8, 0, .2)
    for s, o in (('L', 0), ('R', 1.4)): h.w[s] = h.w[s] + A3(1.4 * sin(w + o), 0, 2 * sin(2 * w + o), 0, 0, 0, 4.0 * sin(3 * w + o) + 2.2 * sin(5 * w + o))
    h.s = A3(-1 + 1.6 * sin(w), 2.4 * sin(w + .8), -.3, .8 * sin(w)); h.s2 = A3(.8 * sin(w - 1.2), 1.4 * sin(w - .8)); return h


def ph_kurve(sg, neig=34, D=1.2, st=.72):
    def f(t):
        p = t / D; h = ph_flug(p, st); h.hd = h.hd + A3(0, 0, -neig * sg); h.r = h.r + A3(-5, 9 * sg, -8 * sg); h.k = h.k + A3(.75 * sg, .15, -.25); h.kd = h.kd + A3(0, 26 * sg, -12 * sg); h.hals = h.hals + A3(0, 12 * sg); h.s[1] = 13 * sg; h.s[3] = 1.6 * sg; a, b = ('L', 'R') if sg > 0 else ('R', 'L'); h.w[a] = h.w[a] + A3(-6, 5, 0, .10, 0, 0, 0); h.w[b] = h.w[b] + A3(5, -4, 0, -.02, 0, 0, 0); return h
    return f


def ph_schweben(p, st=1.0):
    ho, zu, dr, fa, ne, kb = ph_schlag(p, 1.05 * st); h = schweben(p, st); h.fluegel(ho + 8, zu - 12, dr, fa, 1 - .2 * fa, ne + 22, 0); h.hw = A3(-6, 10, 0, .15); h.k = h.k + A3(0, -.35, .25); h.s = h.s * A3(.75, 1, .4, 1); h.s2 = h.s2 * .5; h.frei = 9; return krone_auf(h, .2)


def ph_hover(t, D=1.6): w = TAU * t / D; h = ph_schweben(t / D); h.kd = h.kd + A3(0, 4 * sin(w), 0); h.s[1] = 5 * sin(w); return h


def luft(rate=.625, st=1.0): return lambda t: ph_schweben((t * rate) % 1, st)
def reise(rate=.8, st=1.0, **a): return lambda t: ph_flug((t * rate) % 1, st, **a)


def ausgebreitet(st=1.0, tief=0.0):
    """Schwebt mit weit offenen Schwingen, Brust heraus: Sonnenpose."""
    h = ph_schweben(0, 0); h.hd = A3(-52, 0, 0); h.r = A3(-14, 0, 0); h.h = A3(0, .7 + tief, 0); h.k = A3(0, 1.1, -1.75); h.kd = A3(-10, 0, 0); h.fluegel(42 * st, -14, 0, 0, 1, 16, 6); h.hw = A3(-30, 14, 0, 0); h.fuss('F', (.30, .30, .10), 30, 20, 1); h.fuss('H', (.10, -.35, -.05), 52, 40, 1); h.s = A3(-24, 0, -.6, 0); h.s2 = A3(1.0, 0); h.frei = 9; return krone_auf(h, .9)


def ballen(st=1.0):
    """In der Luft eng zusammengezogen, Schwingen um den Leib: sammelt Kraft."""
    h = ph_schweben(0, 0); h.hd = A3(-30, 0, 0); h.r = A3(20, 0, 0); h.h = A3(0, .5, 0); h.k = A3(0, -1.5, -1.25); h.kd = A3(48, 0, 0); h.hals = A3(26, 0); h.eng = .45; h.fluegel(26, -52, 0, .42, 1, 6, -14); h.hw = A3(0, -30, .3, 0); h.fuss('F', (-.2, .75, .15), 60, 50, 1); h.fuss('H', (-.1, .75, .35), 40, 50, 1); h.s = A3(20, 0, 5, 0); h.s2 = A3(4, 0); h.lid = .5; h.brust = .1; h.frei = 9; h.hul = .92; return h


def ph_speit(h, auf=44):
    h.maul = auf; h.k = h.k + A3(0, -.25, .45); h.kd = h.kd + A3(20, 0, 0); return h


def mische(a, b, k): return a.zu(b, k)


def schrei_z(h, t, z, st=1.0):
    h.kd = h.kd + A3(zittern(t, 1.8), zittern(t + .3, 1.6, 9), zittern(t + .6, 1.2, 8)) * z * st; h.zunge = A3(-8 + 6 * sin(t * 9 * TAU), 6 * sin(t * 7 * TAU)) * z; h.maul += 3 * z * sin(t * 13 * TAU) * .5; return h


def ph_rise(t):
    """Bricht aus dem Kokon (0,3), steht in Flammen auf und schreit (0,7–1,5), stößt sich ab (1,9), schwebt."""
    a = aufgebaeumt(1.05); a.fluegel(64, -16, 0, 0, 1, 10, 4); a.hw = A3(-10, 0, 0, 0); a.maul = 50; a.k = A3(0, .7, -1.1); a.kd = A3(-24, 0, 0); g = geduckt(.9); g.fluegel(66, -6, 0, .05, 1, 6, 0); g.kd = A3(-16, 0, 0); ab = lambda u: heben(ph_schweben(((u - 1.80) / .8) % 1, 1.15), 0)
    h = folge(t, (0, ph_kokon()), (.24, ph_kokon(1.05)), (.50, a, 'a'), (1.5, a), (1.80, g, 'w'), (2.05, ab, 1.5), (3.4, ab, 'l')); z = bogen(t, (.6, 0), (.72, 1), (1.45, 1), (1.6, 0)); schrei_z(h, t, z); krone_auf(h, bogen(t, (.24, 0), (.5, 1), (1.6, 1), (2.4, .2))); h.frei = 9 * weich((t - 1.85) / .2); h.dreh = 0; return h


def takeoff(t):
    """Duckt sich, ein gewaltiger Schlag (1,02) hebt ihn vom Boden."""
    d = geduckt(1.1); d.fluegel(68, -10, 0, 0, 1, 8, 6); d.hw = A3(-8, 0, 0, 0); d.kd = A3(-14, 0, 0); s = ph_schweben(.40, 1.3); s.h = A3(0, .9, .1); s.fluegel(-32, 4, 0, .02, 1, -6, -12); s.maul = 26; ab = lambda u: ph_schweben(((u - 1.02) / .80 + .42) % 1, 1.15)
    h = folge(t, (0, stolz()), (.62, d, 'a'), (.84, d), (1.06, s, 1.5), (1.35, ab, 'w'), (2.6, ab, 'l')); h.frei = 9 * weich((t - .98) / .12); krone_auf(h, bogen(t, (.2, .1), (.6, .8), (1.4, .8), (2.2, .2))); return h


def ph_land(t):
    f = lambda u: _phbrems(u); u = gestampft(.9); u.fluegel(56, -4, 0, .06, 1, 4, 0); u.hw = A3(-8, 0, 0, 0); u.maul = 22; h = folge(t, (0, f), (.70, f, 'l'), (.95, u, 1.3), (1.14, u), (1.7, stolz())); h.h = h.h + A3(0, .07 * ruck(t, .95, 4, 6), 0); h.frei = 9 * (1 - weich((t - .5) / .4)); return krone_auf(h, bogen(t, (0, .2), (.95, .8), (1.7, .05)))


def _phbrems(t): h = ph_schweben((t / .62) % 1, 1.1); heben(h, 2.2 * (1 - weich(t / .95))); h.fuss('H', (.1, .05, .55), -10, -14, 1); h.fuss('F', (.1, .35, .55), 10, -10, 1); return h


def flyvolley(t):
    """Drei Feuerbälle: 0,66 links, 1,20 rechts, 1,74 Mitte; jeder Schuss schiebt ihn zurück."""
    f = luft(1.0, .8); q = lambda y, auf: (lambda u: _kopf(f(u), y, auf)); hol = lambda y: (lambda u: _hol(f(u), y)); h = folge(t, (0, f), (.46, hol(16), 'a'), (.66, q(18, 48), 's'), (.80, q(18, 40)), (1.02, hol(-16)), (1.20, q(-18, 48), 's'), (1.34, q(-18, 40)), (1.56, hol(0)), (1.74, q(0, 52), 's'), (1.92, q(0, 44)), (3.0, f, 'w')); r_ = sum(ruck(t, z, 2.2, 5) for z in (.66, 1.20, 1.74)); h.h = h.h + A3(0, .05, -.22) * r_; h.hd = h.hd + A3(-4 * r_, 0, 0); return h
def _hol(h, y): h.k = h.k + A3(-.02 * y, .45, -.65); h.kd = h.kd + A3(-20, -y * .6, 0); h.maul = 20; h.kehle = .2; h.brust += .15; return h
def _kopf(h, y, auf): h.k = h.k + A3(.012 * y, -.45, .55); h.kd = h.kd + A3(24, y, 0); h.maul = auf; h.kehle = .08; return h


def flybreath(t):
    """Anflug bis 0,96, holt bis 2,46 Luft, speit Feuer senkrecht nach unten bis 4,5."""
    f = luft(.8, .85); an = reise(1.0, .8)
    def hol(u): h = f(u); k = weich((u - 1.1) / 1.2); h.k = h.k + A3(0, .75 * k, -.55 * k); h.kd = h.kd + A3(-30 * k, 0, 0); h.brust += .34 * k; h.kehle += .18 * k; h.maul = 16 + 14 * k; return krone_auf(h, .2 + .7 * k)
    def spei(u): h = f(u); h.k = h.k + A3(.28 * sin((u - 2.5) * 2.2), -.95, .30); h.kd = A3(66 + 4 * sin(u * 5), 9 * sin((u - 2.5) * 2.2), 0); h.hals = A3(24, 0); h.maul = 48; h.kehle = .1 + .05 * sin(u * 9 * TAU); h.hd = h.hd + A3(12, 0, 0); return feuerzittern(krone_auf(h, .9), u, 1)
    return folge(t, (0, an), (.70, an, 'l'), (1.1, f), (1.3, hol), (2.42, hol, 'l'), (2.56, spei, 's'), (4.5, spei, 'l'), (5.1, f), (5.6, f, 'l'))


def featherstorm(t):
    """Zieht die Schwingen weit zurück und schleudert sie nach vorn: Federn fliegen bei 0,84 und 1,56."""
    f = luft(.8, .8); w0 = ausgebreitet(); w0.fluegel(46, 26, 0, .02, 1, 26, 10); w0.k = A3(0, .7, -1.3); w0.maul = 18; v = ausgebreitet(); v.hd = A3(-28, 0, 0); v.fluegel(16, -46, 20, .06, 1, -10, -18); v.k = A3(0, -.1, -.4); v.kd = A3(12, 0, 0); v.maul = 42; v.r = A3(14, 0, 0); return folge(t, (0, f), (.55, w0, 'a'), (.70, w0), (.88, v, 1.8), (1.04, v), (1.34, w0, 'w'), (1.42, w0), (1.60, v, 1.8), (1.80, v), (2.7, f))


def dive(t):
    """Sammelt sich hoch oben (bis 1,3), kippt, stürzt ab 1,38 und fegt flach über den Boden (bis 2,6), zieht hoch."""
    f = luft(.8, .9); a = ausgebreitet(1.3); a.fluegel(62, -4, 0, .05, 1, 10, 4); a.maul = 34; st = absturz(38); st.fluegel(18, 58, 0, .62, .3, -2, 2); st.maul = 26; st.frei = 9; fl = ph_flug(.1, 0); fl.hd = A3(6, 0, 0); fl.fluegel(7, 24, 0, .22, 1, 2, 4); fl.maul = 34; fl.k = fl.k + A3(0, -.35, .35); fl.wind = 14; fl.fuss('F', (.05, .35, .25), 40, -10, 1); zi = ph_flug(.2, 1.1); zi.hd = A3(-24, 0, 0); zi.maul = 14
    def feg(u): h = fl.kopie(); w = u * TAU; h.hd = h.hd + A3(1.5 * sin(w * 2), 0, 9 * sin(w * .9)); return krone_auf(h, .0)
    h = folge(t, (0, f), (.62, a, 'a'), (1.18, a), (1.42, st, 'w'), (1.74, feg, 'w'), (2.55, feg, 'l'), (2.85, zi, 1.5), (3.6, f)); schrei_z(h, t, bogen(t, (.5, 0), (.65, .7), (1.1, .7), (1.25, 0))); h.frei = 9; return h


def ph_skyfall(t):
    """Steigt (bis 1,2), stürzt ab 2,1 als brennender Speer, Aufprall 2,40, Schwingen reißen auf."""
    auf = lambda u: _phsteig(u / .62); hoch = ausgebreitet(1.5); hoch.maul = 46; hoch.kd = A3(-30, 0, 0); kipp = absturz(24); kipp.fluegel(50, 14, 0, .35, .7, -4, 4); s = absturz(68); s.frei = 9; u = gestampft(1.3); u.fluegel(38, -12, 0, .04, 1, -8, -6); u.hw = A3(-10, 0, 0, 0); u.maul = 40; h = folge(t, (0, auf), (1.12, auf, 'l'), (1.42, hoch, 'a'), (1.66, hoch), (2.05, kipp), (2.22, s, 'w'), (2.40, u, 's'), (2.76, u), (3.6, stolz())); h.h = h.h + A3(0, .12 * ruck(t, 2.40, 4, 5), 0); h.frei = 9 * (1 - weich((t - 2.2) / .16)); return krone_auf(h, bogen(t, (1.0, .2), (1.4, 1), (1.8, 1), (2.1, 0), (2.4, .9), (3.6, .05)))
def _phsteig(p): h = ph_schweben(p % 1, 1.1); h.hd = h.hd + A3(-8, 0, 0); h.wind = 3; return h


def salvo(t):
    """Bogenflug, alle 0,41 s ein Feuerstoß, Kopf wandert von Seite zu Seite."""
    f = reise(1.22, .75); w = t / .41; z = bogen(t, (.1, 0), (.35, 1), (4.3, 1), (4.7, 0)); p = w % 1; h = f(t); st = max(0, 1 - p / .45) if t > .2 else 0; y = 24 * sin(t * 1.35 * pi); h.kd = h.kd + A3(20 * z + 8 * st, y * z, 0); h.k = h.k + A3(.014 * y, -.15, .25 * st - .25 * p) * z; h.maul = 10 + 36 * st * z; h.kehle = .12 * p * z; h.hd = h.hd + A3(0, 0, -10 * sin(t * 1.35 * pi)) * z; h.r = h.r + A3(-2.5 * st, 0, 0) * z; return krone_auf(h, .3 * z + .12)


def quake(t):
    """Drei Stampfer: 0,90, 2,04, 3,18. Dazwischen hebt ihn je ein Flügelschlag."""
    a = aufgebaeumt(1.05); a.fluegel(64, -10, 0, 0, 1, 8, 4); a.maul = 30; u = gestampft(1.15); u.fluegel(2, 4, 0, .04, 1, -12, -12); u.maul = 34; h = folge(t, (0, stolz()), (.58, a, 'a'), (.72, a), (.90, u, 's'), (1.14, u), (1.70, a, 'a'), (1.86, a), (2.04, u, 's'), (2.28, u), (2.84, a, 'a'), (3.00, a), (3.18, u, 's'), (3.50, u), (4.1, stolz())); h.h = h.h + A3(0, .09, 0) * sum(ruck(t, z, 4, 6) for z in (.90, 2.04, 3.18)); return krone_auf(h, bogen(t, (0, .05), (.6, .9), (3.4, .9), (4.1, .05)))


def wingstorm(t):
    """Vier Sturmschläge: 0,84, 1,50, 2,16, 2,82."""
    f = luft(.8, .8); a = ausgebreitet(1.25); a.fluegel(60, 6, 0, .02, 1, 18, 8); a.maul = 14; b = ausgebreitet(); b.hd = A3(-30, 0, 0); b.fluegel(-14, -30, 10, .02, 1, -8, -20); b.h = A3(0, 1.15, -.35); b.k = A3(0, .2, -.7); b.kd = A3(8, 0, 0); b.maul = 30; kf = [(0, f), (.50, a, 'a'), (.62, a)]
    for i, z in enumerate((.84, 1.50, 2.16, 2.82)): kf += [(z, b, 1.7), (z + .10, b)] + ([(z + .46, a, 'w')] if i < 3 else [])
    return folge(t, *kf, (3.5, f))


def sow(t, D=5.6):
    """Kreist und streut Glut: rollt sich wechselnd in die Kurve, Schweif schwingt weit aus."""
    w = TAU * t / D; q = sin(pi * min(1, t / D)) ** .4; h = ph_flug((t * 1.0714) % 1, .85); y = sin(w * 2); h.hd = h.hd + A3(0, 0, -26 * y) * q; h.r = h.r + A3(-3, 7 * y, -7 * y) * q; h.k = h.k + A3(.5 * y, .05, -.15) * q; h.kd = h.kd + A3(14, 20 * y, -8 * y) * q; h.s[1] += 24 * sin(w * 4) * q; h.s[3] += 4 * sin(w * 4 - .8) * q; h.s2[1] += 5 * sin(w * 4 - 1.6) * q; h.maul = 10 + 10 * abs(y); return krone_auf(h, .4 * q)


def firering(t):
    """Anflug bis 1,08, dann vier Ringe: 1,92, 2,64, 3,36, 4,08; jedes Mal zusammenziehen und aufreißen."""
    an = reise(1.0, .85); b = ballen(); b.hul = .42; b.fluegel(30, -30, 0, .30, 1, 6, -8); b.hd = A3(-36, 0, 0); a = ausgebreitet(1.0); a.maul = 40; a.h = A3(0, 1.0, 0); kf = [(0, an), (.95, an, 'l'), (1.45, b, 'w'), (1.70, b)]
    for i, z in enumerate((1.92, 2.64, 3.36, 4.08)): kf += [(z, a, 1.7), (z + .16, a)] + ([(z + .50, b, 'w')] if i < 3 else [])
    f = luft(.8, .9); return folge(t, *kf, (4.8, f), (5.4, f, 'l'))


def spin(t):
    """Feuerrad: dreht sich 0,72–1,8 zweimal um die Hochachse, Schweif wird zum Kreis."""
    f = luft(.8, .8); b = ballen(.8); b.hul = .5; r_ = ausgebreitet(.35); r_.hd = A3(-14, 0, -8); r_.fluegel(8, 2, 0, .04, 1, 6, 0); r_.s = A3(-6, -26, 0, -5); r_.s2 = A3(0, -6); r_.k = A3(-.5, .1, -.6); r_.kd = A3(4, -34, 0); r_.maul = 34; r_.wind = 4; h = folge(t, (0, f), (.52, b, 'a'), (.66, b), (.84, r_, 1.5), (1.72, r_), (2.3, f)); k = max(0, min(1, (t - .60) / 1.25)); h.dreh = -720 * (k * k * (3 - 2 * k) if k < 1 else 1) - 14 * bogen(t, (.2, 0), (.5, -1), (.62, -1), (.75, 0)); h.achse = 0; return h


def nova(t, D=6.0, an_=1.08, bum=4.08):
    """Anflug, sammelt sich in einer Kugel aus Schwingen, zittert immer stärker, explodiert (4,08), glüht nach."""
    an = reise(1.0, .85); b = ballen(); a = ausgebreitet(1.35); a.maul = 54; a.kd = A3(-30, 0, 0); a.k = A3(0, 1.3, -2.0); a.h = A3(0, 1.1, 0); f = luft(.8, .8); n = ausgebreitet(.6); n.kd = A3(16, 0, 0); n.maul = 16; n.fluegel(18, -4, 0, .05, 1, 8, 6)
    h = folge(t, (0, an), (an_ - .1, an, 'l'), (an_ + .7, b, 'w'), (bum - .10, b), (bum + .10, a, 1.8), (bum + .55, a), (bum + 1.0, n), (D - .35, f), (D, f, 'l')); z = bogen(t, (an_ + .5, 0), (bum - .2, 1), (bum - .02, 1.4), (bum + .05, 0)); s = sin(t * (1.2 + .5 * z) * TAU); h.h = h.h + A3(.03 * zittern(t, 1, 10), .10 * s + .03 * zittern(t + .4, 1, 12), 0) * z; h.brust += .10 * z * (1 + s)
    for x in 'LR': h.w[x][0] += z * (5 * s + zittern(t, 2, 11)); h.w[x][1] -= z * 5
    schrei_z(h, t, bogen(t, (bum, 0), (bum + .12, 1), (bum + .6, 1), (bum + .8, 0))); return krone_auf(h, bogen(t, (0, .12), (an_ + .6, 0), (bum - .1, 0), (bum + .1, 1), (bum + 1.2, .6), (D, .12)))


def supernova(t): return nova(t, 6.0, .6, 5.0)


def flyroar(t):
    f = luft(.8, .8); a = ausgebreitet(1.2); a.k = A3(0, 1.2, -1.9); a.kd = A3(-26, 0, 0); a.maul = 22; b = ausgebreitet(1.05); b.hd = A3(-34, 0, 0); b.k = A3(0, .1, -.3); b.kd = A3(6, 0, 0); b.maul = 54; h = folge(t, (0, f), (.46, a, 'a'), (.60, a), (.74, b, 1.7), (1.75, b), (2.6, f)); z = bogen(t, (.66, 0), (.78, 1), (1.7, 1), (1.9, 0)); schrei_z(h, t, z, 1.3)
    for s in 'LR': h.w[s][0] += z * 6 * sin(t * 2.2 * TAU); h.w[s][6] += z * zittern(t, 4, 9)
    return krone_auf(h, bogen(t, (.2, .2), (.7, 1), (1.8, 1), (2.6, .2)))


def flyhit(t):
    f = luft(.8, .8); a = ph_schweben(.2, .3); a.h = A3(-.2, .1, -.45); a.hd = A3(-52, 8, -14); a.k = A3(-.5, 1.3, -1.9); a.kd = A3(-16, -26, -18); a.maul = 34; a.lid = 1; a.fluegel(44, -20, 0, .22, .9, 20, 12); a.fluegel(hoch=20, falt=.3, seite='R'); return krone_auf(folge(t, (0, f), (.12, a, 'a'), (.6, f)), bogen(t, (0, .2), (.12, .8), (.6, .2)))


def deathfinal(t):
    """Schreit auf, stürzt trudelnd ab (Aufschlag 1,7), liegt, hebt noch einmal den Kopf, verglüht."""
    a = ausgebreitet(1.3); a.maul = 54; a.kd = A3(-34, 18, 14); a.k = A3(0, 1.4, -2.1); tr = absturz(30); tr.hd = A3(26, 0, -34); tr.fluegel(38, 10, 0, .35, .9, 0, 14); tr.fluegel(hoch=4, falt=.5, seite='R'); tr.maul = 30; tr.fuss('F', (.2, .4, .2), 20, 10, 1); l = kugel(.72); l.h = A3(.2, -1.62, .1); l.hd = A3(2, 0, -16); l.r = A3(4, 0, -8); l.k = A3(1.0, -4.65, 1.05); l.kd = A3(6, 20, -50); l.maul = 20; l.lid = 1; l.fluegel(1, 6, 0, .10, 1, -8, 2); l.fluegel(hoch=-20, zurueck=22, falt=.30, bieg=6, seite='R'); l.hw = A3(-10, 0, -.4, 0); l.s = A3(-8, 14, -.2, 2); l.s2 = A3(.3, 2); l.zunge = A3(12, 12); k = l.kopie(); k.k = A3(.6, -3.5, .7); k.kd = A3(-18, 6, -14); k.lid = .35; k.maul = 30
    h = folge(t, (0, luft(.8, .8)), (.30, a, 'a'), (.72, a), (1.2, tr, 'w'), (1.52, tr), (1.70, l, 's'), (2.5, l), (3.1, k, 'w'), (3.6, k), (4.3, l, 1.6), (5.0, l)); h.h = h.h + A3(0, .14 * ruck(t, 1.7, 3.5, 5), 0); h.dreh = 200 * bogen(t, (.72, 0), (1.70, 1)); h.achse = 0; h.frei = 9 * (1 - weich((t - 1.45) / .2)); schrei_z(h, t, bogen(t, (.2, 0), (.34, 1), (.8, 1), (1.0, 0))); return krone_auf(h, bogen(t, (0, .2), (.3, 1), (1.0, .8), (1.7, 0), (5, 0)))


def spiritcall(t):
    """Ruft die Geister (1,08): Kopf in den Himmel, Schwingen heben sich langsam, bis 3,4 lösen sie sich."""
    f = luft(.8, .8); a = ballen(.7); a.hul = .7; b = ausgebreitet(1.4); b.kd = A3(-52, 0, 0); b.k = A3(0, 1.3, -2.3); b.maul = 48; h = folge(t, (0, f), (.70, a, 'a'), (.86, a), (1.10, b, 1.6), (3.4, b), (4.2, f), (4.6, f, 'l')); z = bogen(t, (1.0, 0), (1.15, 1), (3.3, 1), (3.6, 0)); w = t * .8 * TAU; h.k = h.k + A3(.25 * sin(w), .06 * sin(2 * w), 0) * z; h.kd = h.kd + A3(0, 12 * sin(w), 8 * sin(w)) * z
    for s, sg in (('L', 1), ('R', -1)): h.w[s] = h.w[s] + A3(8 * sin(w * 1.5 + sg * .5), 0, 0, 0, 0, 0, 5 * sin(w * 1.5 - .6)) * z
    schrei_z(h, t, z * .6); return krone_auf(h, bogen(t, (.7, 0), (1.1, 1), (3.4, 1), (4.4, .2)))


def eclipse(t):
    """Verdunkelung: wächst mit ausgebreiteten Schwingen langsam in die Höhe, reißt bei 4,14 die Finsternis herab."""
    f = luft(.8, .8); g = lambda u: _glut(u); b = ausgebreitet(.3); b.hd = A3(-24, 0, 0); b.fluegel(-22, -22, 0, .02, 1, -12, -16); b.maul = 52; b.kd = A3(28, 0, 0); b.k = A3(0, -.3, -.2); h = folge(t, (0, f), (1.0, g, 'w'), (3.86, g, 'l'), (4.14, b, 's'), (4.55, b), (5.4, f), (5.8, f, 'l')); schrei_z(h, t, bogen(t, (4.1, 0), (4.16, 1), (4.6, 1), (4.8, 0))); return krone_auf(h, bogen(t, (.4, .2), (1.2, 1), (4.6, 1), (5.6, .2)))
def _glut(u): h = ausgebreitet(.9 + .16 * (u - 1)); q = (u - 1) / 3; h.h = h.h + A3(0, .35 * q + .06 * sin(u * 3), 0); h.kd = A3(-14 - 26 * q, 0, 0); h.k = h.k + A3(0, .2 * q, -.2 * q); h.maul = 10 + 18 * q; h.brust = .08 + .16 * q; [h.w.__setitem__(s, h.w[s] + A3(2.5 * sin(u * 2.6), 0, 0, 0, 0, 0, 3 * sin(u * 7) * q)) for s in 'LR']; return h


def wingblades(t):
    """Klingen aus Federn: 0,78 rechte, 1,50 linke, 2,34 beide Schwingen."""
    f = luft(.8, .8)
    def hol(sg): h = ausgebreitet(.8); h.hd = A3(-34, 16 * sg, 14 * sg); a, b = ('R', 'L') if sg > 0 else ('L', 'R'); h.w[a] = A3(60, 28, 0, .02, 1, 16, 8); h.w[b] = A3(16, -8, 0, .1, 1, 6, 0); h.kd = A3(4, -18 * sg, 0); h.k = A3(0, .3, -.9); h.maul = 16; return h
    def hieb_(sg): h = ausgebreitet(.6); h.hd = A3(-24, -26 * sg, -16 * sg); a, b = ('R', 'L') if sg > 0 else ('L', 'R'); h.w[a] = A3(-16, -52, 24, .04, 1, -14, -18); h.w[b] = A3(34, 14, 0, .08, 1, 8, 4); h.kd = A3(12, 14 * sg, 0); h.k = A3(0, -.1, -.35); h.maul = 38; return h
    a2 = ausgebreitet(1.35); a2.fluegel(62, 24, 0, .02, 1, 22, 10); a2.maul = 22; b2 = ausgebreitet(.6); b2.hd = A3(-14, 0, 0); b2.fluegel(-8, -56, 24, .05, 1, -12, -20); b2.maul = 50; b2.kd = A3(14, 0, 0); b2.k = A3(0, -.5, .1); return folge(t, (0, f), (.48, hol(1), 'a'), (.62, hol(1)), (.80, hieb_(1), 1.7), (.94, hieb_(1)), (1.24, hol(-1), 'w'), (1.34, hol(-1)), (1.52, hieb_(-1), 1.7), (1.66, hieb_(-1)), (2.02, a2, 'w'), (2.16, a2), (2.36, b2, 1.8), (2.60, b2), (3.6, f))


# ---- neue Angriffe des Phönix (Rate 1,0)
def talonrake(t):
    """Zieht flach über den Boden, Hinterkrallen voraus (0,9–2,0), reißt hoch."""
    f = luft(.8, .9); an = ph_flug(.1, .4); an.hd = A3(14, 0, 0); an.fluegel(30, 10, 0, .10, 1, 6, 4); kr = ausgebreitet(.8); kr.hd = A3(-46, 0, 0); kr.h = A3(0, .1, -.2); kr.fluegel(46, -10, 0, .04, 1, 18, 8); kr.fuss('H', (.10, -.25, 1.45), -28, -26, 1); kr.fuss('F', (.15, .35, .75), 10, -20, 1); kr.k = A3(0, .35, -.75); kr.kd = A3(26, 0, 0); kr.maul = 34; kr.wind = 8
    def zieh(u): h = kr.kopie(); w = u * 2.1 * TAU; h.w['L'][0] += 7 * sin(w); h.w['R'][0] += 7 * sin(w); h.f['HL'] = h.f['HL'] + A3(0, .10 * sin(w), .16 * sin(w), 12 * sin(w), 0); h.f['HR'] = h.f['HR'] + A3(0, -.10 * sin(w), -.16 * sin(w), -12 * sin(w), 0); h.hd = h.hd + A3(0, 0, 4 * sin(w * .5)); return h
    h2 = ph_flug(.35, 1.2); h2.hd = A3(-26, 0, 0); return krone_auf(folge(t, (0, f), (.50, an, 'w'), (.86, zieh, 1.5), (2.0, zieh, 'l'), (2.18, h2, 1.4), (2.4, f)), .3)


def helixdive(t):
    """Schraubt sich mit angelegten Schwingen um die eigene Achse in die Tiefe (Aufschlag 2,2)."""
    f = luft(.8, .9); a = ausgebreitet(1.3); a.maul = 30; s = absturz(58); s.fluegel(14, 60, 0, .78, .2, 0, 2); s.frei = 9; s.wind = 12; u = gestampft(1.2); u.fluegel(44, -14, 0, .02, 1, -4, 0); u.hw = A3(-8, 0, 0, 0); u.maul = 44; h = folge(t, (0, f), (.45, a, 'a'), (.62, a), (.95, s, 'w'), (2.02, s), (2.2, u, 's'), (2.45, u), (2.8, stolz())); k = max(0, min(1, (t - .70) / 1.42)); q = 1080 * k ** 1.5 if t < 2.12 else 1080
    if 0 < k < 1: h.hd = h.hd + A3(0, 0, 0); h.x['Root'] = q
    h.rolle = q; h.frei = 9 * (1 - weich((t - 2.02) / .14)); h.h = h.h + A3(0, .10 * ruck(t, 2.2, 4, 6), 0); return krone_auf(h, bogen(t, (0, .2), (.5, 1), (1.0, 0), (2.1, 0), (2.3, 1), (2.8, .1)))


def ei(st=1.0):
    h = ballen(st); h.hd = A3(-8, 0, 0); h.r = A3(30, 0, 0); h.h = A3(0, .2, 0); h.k = A3(0, -2.6, -1.75); h.kd = A3(74, 0, 0); h.eng = .34; h.fluegel(34, -30, 0, .62, 2.4, -30, -18); h.hw = A3(16, -20, .35, 0); h.fuss('F', (-.15, .95, -.1), 70, 60, 1); h.fuss('H', (-.1, 1.15, .45), 40, 60, 1); h.s = A3(-14, 0, -15, 0); h.s2 = A3(-19, 0); h.lid = 1; h.maul = 0; h.frei = 9; h.x['PlumeC1'] = A3(-14, 0, 0); h.hul = 1; return h


def sunegg(t): h = folge(t, (0, luft(.8, .8)), (.38, ausgebreitet(1.2), 'a'), (.50, ausgebreitet(1.2)), (1.2, ei(), 'w')); return h
def suneggloop(t, D=2.0):
    w = TAU * t / D; h = ei(); h.h = h.h + A3(0, .10 * sin(w), 0); h.brust = .08 + .08 * sin(2 * w); h.hd = h.hd + A3(2 * sin(w), 0, 2.5 * sin(w + 1))
    for s in 'LR': h.w[s][0] += 2.5 * sin(2 * w); h.w[s][6] += 2 * sin(2 * w + .5)
    return h
def suneggburst(t): a = ausgebreitet(1.4); a.maul = 54; a.kd = A3(-28, 0, 0); a.h = A3(0, 1.2, 0); f = luft(.8, .8); h = folge(t, (0, ei()), (.16, ei(1.06)), (.36, a, 1.6), (.78, a), (1.4, f)); schrei_z(h, t, bogen(t, (.28, 0), (.4, 1), (.8, 1), (.95, 0))); return krone_auf(h, bogen(t, (.2, 0), (.36, 1), (.8, 1), (1.4, .2)))


def mirrorflight(t):
    """Rolle nach links, teilt sich in Spiegelbilder (1,2), schwebt drohend."""
    f = luft(.8, .8); a = ph_flug(.0, .6); a.hd = A3(-6, 0, 0); a.fluegel(30, 16, 0, .45, 1, 0, 0); b = ausgebreitet(1.1); b.maul = 40; h = folge(t, (0, f), (.35, a, 'w'), (.95, a), (1.2, b, 1.6), (1.5, b), (2.0, f)); h.rolle = 360 * weich((t - .30) / .75); return krone_auf(h, bogen(t, (0, .2), (.9, 0), (1.2, 1), (2.0, .2)))


def rimstorm(t): h = ph_kurve(1, 46, 1.6, .9)(t); h.kd = h.kd + A3(14, 16, 0); h.maul = 22 + 8 * sin(TAU * t / 1.6); return h


PH_BODEN = dict(Walk=(ph_gang(walk), 1.15, 1), Move=(ph_gang(move), .9, 1), Combo=(combo, 3.3, 0), TailSwipe=(schwanzfeger, 2.1, 0), Breath=(breath, 4.3, 0), Hit=(hit, .6, 0), Stagger=(stagger, 4.0, 0), ChargeWind=(chargewind, 1.2, 0), Charge=(charge, .64, 1), Roar=(ph_roar, 2.2, 0), Bite=(bite, 1.35, 0))
PHOENIX = dict(Idle=(ph_idle, 6, 1), **PH_BODEN, Fly=(ph_fly, 2.5, 1), Glide=(ph_gleiten, 1.5, 1), Hover=(ph_hover, 1.6, 1), FlyTurnL=(ph_kurve(1), 1.2, 1), FlyTurnR=(ph_kurve(-1), 1.2, 1), Rise=(ph_rise, 3.4, 0), TakeOff=(takeoff, 2.6, 0), Land=(ph_land, 1.7, 0), FlyVolley=(flyvolley, 3.0, 0), FlyBreath=(flybreath, 5.6, 0), FeatherStorm=(featherstorm, 2.7, 0), Dive=(dive, 3.6, 0), SkyFall=(ph_skyfall, 3.6, 0), Salvo=(salvo, 4.8, 0), Quake=(quake, 4.1, 0), WingStorm=(wingstorm, 3.5, 0), Sow=(sow, 5.6, 0), FireRing=(firering, 5.4, 0), Spin=(spin, 2.3, 0), Nova=(nova, 6.0, 0), FlyRoar=(flyroar, 2.6, 0), FlyHit=(flyhit, .6, 0), DeathFinal=(deathfinal, 5.0, 0), SpiritCall=(spiritcall, 4.6, 0), WingBlades=(wingblades, 3.6, 0), Eclipse=(eclipse, 5.8, 0),
               TalonRake=(talonrake, 2.4, 0), HelixDive=(helixdive, 2.8, 0), SunEgg=(sunegg, 1.2, 0), SunEggLoop=(suneggloop, 2.0, 1), SunEggBurst=(suneggburst, 1.4, 0), MirrorFlight=(mirrorflight, 2.0, 0), RimStorm=(rimstorm, 1.6, 1), Supernova=(supernova, 6.0, 0))


def mit_kranz(f, d, s):
    """Sonnenring hinter dem Kopf dreht sich in jedem Clip mit (Vierteldrehungen, damit Schleifen schließen)."""
    v = 90 * max(1, round(d / 4)) / d if s else 22
    def g(t): h = f(t); h.x['PlumeRad'] = A3(0, 0, v * t); return h
    return g


def liste(wer): return LAVA if wer == 'lava' else PHOENIX


def alle(wer, art='pc', nur=None):
    r = rig(wer); aus = []
    for n, (f, d, s) in liste(wer).items():
        if nur and n not in nur: continue
        b = B.clip(r, mit_kranz(f, d, s) if wer == 'phoenix' else f, d, bool(s)); D, P, M = B.bahnen(r, b, d, tol=.0009 if art == 'pc' else .0016); aus.append((n, None, D, P, M))
    return aus


if __name__ == '__main__':
    import stab
    from PIL import Image
    wer, ziel, *cl = sys.argv[1:]; r = rig(wer); L = liste(wer); bl = []; n = 7
    for c in cl:
        f, d, s = L[c]; o, _ = stab.blatt(r, c, f, d, bool(s), n=n, sp=n, blick=('seite', 'schraeg') if len(cl) < 5 else ('seite',), weit=19 if wer == 'phoenix' and c not in PH_BODEN else 17 if c in ('Fly', 'Glide', 'Hover', 'SkyFall', 'Land', 'FlyTurnL', 'FlyTurnR', 'Leap', 'DiveLava', 'EmergeLava') else 14); bl.append(o)
    w = max(b.width for b in bl); o = Image.new('RGB', (w, sum(b.height for b in bl))); y = 0
    for b in bl: o.paste(b, (0, y)); y += b.height
    o.resize((o.width * 2 // 3, o.height * 2 // 3), Image.LANCZOS).save(ziel, quality=88)
