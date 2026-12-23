"""Stäbe aus Holz, Elfenbein und Bein."""
from stabteile import *
aus = lambda w: (np.sin(w), 0, -np.cos(w))          # Achse, um die sich etwas beim Winkel w nach außen neigt
ri = lambda w, r=1.0, y=0.0: A3(np.cos(w) * r, y, np.sin(w) * r)


def kralle(w, r0, y0, bauch, y1, rs, dick=.020, c=GO, stoff='metall', yb=None, haken=0.0, g=1.0, n=12, grat=True):
    """Fassungskralle beim Winkel w: vom Kranz (r0, y0) über den Bauch zur Spitze (rs, y1), mit Grat auf dem Rücken, flach auslaufend."""
    yb = yb or (y0 + y1) * .5; P = kurve([ri(w, r0, y0), ri(w, r0 + (bauch - r0) * .72, y0 + (yb - y0) * .45), ri(w, bauch, yb), ri(w, rs + (bauch - rs) * .55, yb + (y1 - yb) * .62), ri(w, rs, y1)] + ([ri(w, rs + haken, y1 + abs(haken) * .5)] if haken else [])); T = ri(w + TAU / 4)
    q = np.array([(1.35, 0), (.45, .72), (-.40, .86), (-.85, .42), (-.85, -.42), (-.40, -.86), (.45, -.72)]) if grat else None; Q = np.cross(T, P[1] - P[0]) @ ri(w) > 0
    if q is not None and not Q: q = (q * [-1, 1])[::-1]
    m = rohr(P, lambda t: dick * (1.15 - .95 * t ** 1.5), n, stoff, c, quer=q, up=T if grat else None); return me(m, c) if g >= 1 else gl(m, g)

@stab('Lehrling', 'Lehrlingsstab', '#b48cff', note='Handgeschnitzte Eiche mit Messingfassung; fünf Krallen öffnen sich um einen schwebenden Amethyst, drei Splitter umkreisen ihn.')
def _(a):
    pr = [(.106, -.66), (.112, -.46), (.128, -.30), (.120, -.02), (.108, .22), (.098, .34), (.088, .62), (.098, .74), (.080, .86), (.073, 1.20), (.066, 1.55), (.060, 1.86), (.066, 2.0)]; R = rad(pr)
    a += schaft(pr, 'eiche', '#b06c3a', 44, mod=lambda w, y: 1 + .060 * np.cos(5 * w + y * 7.5) * np.clip((y - .84) * 6, 0, 1) * np.clip((1.92 - y) * 6, 0, 1))
    a += wickel(-.44, .22, R, .078, .015, 'leder', '#6e3d22', naht='#e8c890') + zierband(.235, .335, .116, .110, GO) + ringe(-.462, .116, .016, .020, art='kordel') + knauf(-.545, .110, GO, stein=('#5a14d0', '#b07aff')) + zierband(-.555, -.482, .118, .116, GO, rand=.010)
    a += ringe(.62, .090, .012, .016, art='rund') + ringe(.86, .084, .012, .016, art='rund') + gl(kugel(.105, 28, 'eiche', '#b87a48').s_(1, .9, 1).t(0, .74, 0), .15) + sum(auge_stein(ri(w, .100, .74), ri(w), .020, ('#5a14d0', '#b07aff'), n=8, seed=i) for i, w in enumerate(np.arange(4) * TAU / 4))
    a += runenreihe(1.00, 1.78, lambda y: R(y) * 1.02, ['gamma', 'raute', 'sigma', 'pfeil', 'stufe', 'omega'], .080, .0062, '#9a58ff', ph=0, seiten=2)
    # Fassung: Kelch, Krallen, Kristall
    a += zierband(1.90, 1.985, .066, .074, GO) + me(dreh(spline([(.070, 1.985), (.092, 2.02), (.100, 2.06), (.080, 2.075), (.0, 2.05)], je(voll=4, pc=2, q=1)), 32, 'metall', GO)) + ringe(2.055, .094, .010, .012, art='kordel')
    for i in range(5):
        w = i * TAU / 5 + .3; k = a.kn(f'Kralle{i}', ri(w, .080, 2.05), auf=dict(r=[(aus(w), 27)]), ruhe=dict(r=[(aus(w), 1.6, 3, i / 5)]), stoss=dict(r=[(aus(w), 22)]), von=i * .12)
        a.teil(kralle(w, .082, 2.04, .172, 2.41, .075, .021, haken=.022, yb=2.22) + me(kugel(.017, 10, 'metall', GO).t(*ri(w, .098, 2.43)), GO) + me(sum(platte([(-.020, 0), (0, -.012), (.020, 0), (.012, .05), (0, .085), (-.012, .05)], .010, .003, 'metall', GO, woelb=.006, unten=False).r(0, 0, 0).t(0, 0, .0) for _ in (0,)).r(-12, 90 - np.degrees(w), 0).t(*ri(w, .118, 2.085)), GO), k)
    a.kn('Kristall', (0, 2.29, 0), auf=dict(t=(0, .02, 0)), ruhe=dict(t=[((0, .010, 0), 2, 0)]), dreh=((0, 1, 0), .06, .5, 1.3, 3), stoss=dict(s=1.22)); a.teil(tropfenstein(.088, .47, 8, ('#4a10c0', '#b880ff'), 3).t(0, 2.30, 0) + sum(tropfenstein(.026, .15, 6, ('#5a1cd0', '#c898ff'), 5 + i).r(0, 0, 24).t(.052, 2.17, 0).r(0, i * 120, 0) for i in range(3)), 'Kristall')
    a.kn('Reif', (0, 2.20, 0), auf=dict(t=(0, .05, 0), s0=.86, s=1.12), ruhe=dict(r=[((1, 0, 0), 7, 2, 0), ((0, 0, 1), 7, 2, .25)]), dreh=((0, 1, 0), -.08, -.45, -1.0, -2)); a.teil((me(torus(.196, .0085, 44, 8, stoff='metall', c=GO), GO) + sum((kugel(.015, 10, 'metall', GO) if i % 2 else tropfenstein(.014, .05, 6, ('#8a4af0', '#f0e0ff'), i)).t(*ri(i * TAU / 8, .196)) for i in range(8))).t(0, 2.20, 0), 'Reif')
    a.kn('Bahn', (0, 2.32, 0), dreh=((0, 1, 0), .10, -.7, -1.6, -3))
    for i in range(3): w = i * TAU / 3; k = a.kn(f'Splitter{i}', ri(w, .13, 2.32), 'Bahn', auf=dict(t=ri(w, .13, (i - 1) * .05), s0=.35, s=1.15), ruhe=dict(r=[((1, 0, 0), 20, 3, i / 3)], t=[((0, .018, 0), 3, i / 3)]), stoss=dict(t=ri(w, .10))); a.teil(tropfenstein(.022, .10, 6, ('#7a30f0', '#d0a8ff'), 11 + i).t(*ri(w, .13, 2.32)), k)
    a.teil(schein((0, 2.30, 0), .20, '#7a3ae8', (0, 0, 1)) + schein((0, 2.30, 0), .20, '#7a3ae8', (1, 0, 0)), 'Kristall')


@stab('Wurzelholz', 'Wurzelholz', '#6aff9a', note='Drei Wurzeln winden sich um eine grüne Lichtader. Beim Zeichnen lösen sich die Wurzelfinger vom Kristall, Leuchtpilze und Blätter treiben aus.')
def _(a):
    wz = []; rz = np.random.default_rng(8)
    for s in range(3):   # drei Stränge, dazwischen Licht
        y = np.linspace(.26, 1.98, 13); r = np.interp(y, [.26, .5, 1.1, 1.7, 1.98], [.030, .062, .058, .052, .056]); w = s * TAU / 3 + (y - .26) * 2.5 + .18 * np.sin(y * 7 + s); P = np.stack([np.cos(w) * r, y, np.sin(w) * r], 1); P[:, [0, 2]] += rz.normal(0, .004, (13, 2)); wz.append((P, w))
        m = stamm(P, np.interp(y, [.26, .9, 1.98], [.066, .042, .036]), 18, 'rinde', '#ffffff', rille=.16, seed=s + 3, seg=je(voll=5, pc=4, q=2), dunkel=1.0, mat='atlas'); m.C = np.clip(m.C / m.C.mean(), .45, 1.5) * misch('#4a2f20', '#7a553a', np.clip((m.P[:, 1] - .3) / 1.6, 0, 1)); a += m
    a += rohr(kurve([(.006, .5, 0), (-.006, .9, .006), (.006, 1.3, 0), (0, 1.7, -.006), (0, 2.04, 0)]), lambda t: .030, je(voll=9, pc=7, q=4), 'kristall', '#28d85a').stoff('leucht')
    pr = [(.112, -.64), (.116, -.44), (.130, -.20), (.122, .06), (.104, .26), (.092, .36)]; R = rad(pr); g = schaft(pr, 'rinde', '#6a452e', 44, mod=lambda w, y: 1 + .05 * np.cos(4 * w + y * 6) + .03 * np.cos(9 * w - y * 11)); a += g
    a += wickel(-.34, .14, R, .062, .013, 'leder', '#3a2a22', naht='#a8c89a') + ringe(-.42, .121, .015, .022, SI, art='kordel') + ringe(.205, .116, .015, .022, SI, art='kordel') + knauf(-.55, .108, SI, stein=('#0a7a3a', '#7affa8'))
    for i in range(5): w = i * TAU / 5; a += dorn(kurve([ri(w, .075, -.50), ri(w + .15, .118, -.55), ri(w + .35, .126, -.64), ri(w + .55, .098, -.70)]), .030, .004, 9, 'rinde', ('#6a452e', '#9a7a55'), 3, seed=i)
    a += sum(kugel(.040 * f, 12, 'moos', c).s_(1, .5, 1).r(0, 0, -70).t(.098, 0, 0).r(0, w, 0).t(0, y, 0) for f, c, w, y in ((1, '#6a9a3a', 20, .30), (.8, '#7ab04a', 75, .34), (.9, '#5a8a34', 200, .33), (.6, '#8ac05a', 160, .29)))
    # Runen in Silberplättchen
    for i, (y, n) in enumerate([(.62, 'haken'), (1.00, 'raute'), (1.38, 'omega')]):
        w = [40, 190, 320][i]; r = .104 - i * .004; a += (me(platte(kreis2d(.052, 20, .062), .012, .004, 'metall', SI), SI) + rune(n, .066, .0052, '#38e06a').t(0, 0, .013)).t(0, y, r).r(0, w, 0) + ringe(0, r - .008, .006, .010, SI).r(4 * (-1) ** i, 0, 3).t(0, y, 0)
    # Wurzelfinger, je zwei Glieder
    for i in range(6):
        w = i * TAU / 6 + .2; P = kurve([ri(w, .058, 1.93), ri(w + .10, .118, 2.06), ri(w + .22, .150, 2.20), ri(w + .30, .118, 2.34), ri(w + .34, .064, 2.45), ri(w + .20, .050, 2.50)]); k0 = a.kn(f'Finger{i}a', ri(w, .06, 1.96), auf=dict(r=[(aus(w), 17)]), ruhe=dict(r=[(aus(w), 1.8, 2, i / 6)]), stoss=dict(r=[(aus(w), 14)]), von=i * .10); k1 = a.kn(f'Finger{i}b', ri(w + .22, .150, 2.20), k0, auf=dict(r=[(aus(w + .2), 38)]), ruhe=dict(r=[(aus(w), 3, 3, i / 6 + .2)]), stoss=dict(r=[(aus(w), 24)]), von=.2 + i * .10)
        m = dorn(P[::je(voll=1, pc=1, q=2)], .036, .006, 13, 'rinde', ('#5a3a28', '#a07c58'), 1, seed=i + 20, rille=.14); a.entlang(m, [k0, k1], .5)
        if i % 2 == 0: q = ri(w + .22, .165, 2.22); kb = a.kn(f'Trieb{i}', q, k1, auf=dict(s0=.02, s=1.0, r=[(aus(w), 20)]), ruhe=dict(r=[(aus(w), 6, 3, i * .2)]), von=.5); a.teil(blatt([q, q], [ri(w, 1, .7), ri(w + .9, .8, 1)], [UP, UP], [.11, .085], [.060, .050], ('#3a8a3a', '#b8f06a'), 'oval', seed=i), kb)
    # Leuchtpilze
    for i, (y, w, r, s) in enumerate([(.86, 1.0, .088, 1.0), (.92, 1.5, .084, .7), (1.24, 3.6, .082, .95), (1.62, 5.2, .078, .8), (1.58, 5.7, .076, .55)]):
        p = ri(w, r * .8, y); d = norm(ri(w, 1, .55)); k = a.kn(f'Pilz{i}', p, auf=dict(s0=.72, s=1.18), ruhe=dict(r=[(aus(w), 4, 2, i * .3)]), stoss=dict(s=1.35), von=.12 * i); a.teil(setz(rohr([(0, 0, 0), (.004, .03, 0), (0, .058, 0)], .0085, 8, 'horn', '#e8e0c8') + dreh(spline([(0, .092), (.024, .086), (.040, .066), (.042, .054), (.030, .056), (.008, .060)], je(voll=4, pc=3, q=1)), 18, 'bluete', '#48e884', hart=120).stoff('leucht') + gl(sum(kugel(.0055, 6, 'weiss', '#d8ffe8').stoff('leucht').t(*ri(j * 2.4, .026 - .004 * (j % 3), .078 + .003 * (j % 3))) for j in range(5)), 0), p, d).s_(1) if False else setz((rohr([(0, 0, 0), (.004, .03, 0), (0, .058, 0)], .0085, 8, 'horn', '#e8e0c8') + dreh(spline([(0, .092), (.024, .086), (.040, .066), (.042, .054), (.030, .056), (.008, .060)], je(voll=4, pc=3, q=1)), 18, 'bluete', '#30d870', hart=120).stoff('leucht')).s_(s), p, d), k)
    a.kn('Kristall', (0, 2.27, 0), auf=dict(t=(0, .015, 0), s0=1, s=1.06), ruhe=dict(t=[((0, .006, 0), 2, 0)]), dreh=((0, 1, 0), .04, .3, .9, 2.4), stoss=dict(s=1.2)); a.teil(sum(spitze(ri(w, r, 2.10), ri(w, x, 1), h, b, 6, ('#0a7a34', '#8affb0'), 'kristall', 'leucht', 30 + i, ringe=4) for i, (w, r, x, h, b) in enumerate([(0, 0, .04, .445, .056), (.8, .035, .30, .29, .034), (2.6, .035, .34, .26, .032), (4.0, .036, .36, .31, .034), (5.3, .034, .28, .23, .030)])) + schein((0, 2.28, 0), .20, '#1ad860', (0, 0, 1)) + schein((0, 2.28, 0), .20, '#1ad860', (1, 0, 0)), 'Kristall')


@stab('Elfenbein', 'Elfenbein', '#7ad8ff', note='Gedrechseltes Elfenbein mit offener Spirale um einen Lichtkern. Sechs Lilienblätter öffnen sich, darüber schwebt ein goldener Reif mit Lichtstrahlen.')
def _(a):
    EL, E2 = '#f8eedc', '#e0cca8'; pr = [(.100, -.62), (.110, -.50), (.104, -.40), (.122, -.24), (.126, -.10), (.110, .06), (.100, .16), (.112, .26), (.100, .34)]; R = rad(pr)
    a += gl(schaft(pr, 'knochen', EL, 48, mod=lambda w, y: 1 + .030 * np.cos(10 * w) * np.exp(-((y + .16) / .16) ** 4)), .30) + sum(ringe(y, R(y) - .004, .010, .012, GO, art='rund') for y in (-.40, .16)) + zierband(-.555, -.475, .112, .110, GO, rand=.011) + zierband(.235, .315, .116, .108, GO, rand=.012) + knauf(-.55, .104, GO, stein=('#0a6ac0', '#9ae8ff'))
    for i in range(10): w = (i + .5) * TAU / 10; a += rohr(kurve([ri(w, R(y) + .002, y) for y in (-.34, -.25, -.16, -.07, .02)], 3), lambda t: .0045 * np.sin(np.pi * np.clip(t, .04, .96)) + .001, 6, 'metall', GO, 1.0)
    # gedrechselte Wülste und offene Spirale
    a += gl(schaft([(.100, .32), (.088, .40), (.060, .46), (.082, .54), (.082, .60), (.056, .68), (.066, .74)], 'knochen', EL, 40), .30) + ringe(.57, .080, .012, .014, GO, art='perl') + ringe(.735, .066, .010, .014, GO)
    for s in range(3): P = helix(.74, 1.78, lambda y: .046 + .012 * np.sin((y - .74) / 1.04 * np.pi), 2.0, n=je(voll=70, pc=44, q=18), ph=s / 3); a += gl(rohr(P, lambda t: .0235 - .004 * t, je(voll=14, pc=11, q=6) / S.q, 'knochen', EL), .30) + (rohr(P * [1.27, 1, 1.27], .0045, 5, 'metall', GO, 1.0) if S.art != 'q' else M())
    a.kn('Kern', (0, 1.26, 0), dreh=((0, 1, 0), -.10, -.5, -1.2, -3), stoss=dict(s=(1.3, 1, 1.3))); a.teil(facetten([(0, .74, 0), (.022, .86, 0), (.026, 1.26, 1), (.022, 1.66, 2), (0, 1.78, 2)], 6, '#1a9af0', '#a8ecff', seed=2) + sum(tropfenstein(.012, .06, 5, ('#1a8ae0', '#a8f0ff'), i).t(*ri(i * 2.2, .040, .86 + i * .155)) for i in range(6)), 'Kern')
    a += ringe(1.78, .060, .010, .014, GO) + gl(schaft([(.060, 1.78), (.066, 1.84), (.050, 1.90), (.066, 1.97), (.074, 2.02), (.050, 2.05), (0, 2.06)], 'knochen', EL, 36), .30) + ringe(1.90, .052, .012, .014, GO, art='kordel') + runenreihe(.40, .40, .090, ['raute'], .055, .005, '#30b0ff', seiten=3)
    # Lilie: sechs Blätter in zwei Kränzen, je mit goldener Rippe
    for i in range(6):
        w = i * TAU / 6; o = i % 2; k = a.kn(f'Blatt{i}', ri(w, .048, 2.02), auf=dict(r=[(aus(w), 34 if o else 25)]), ruhe=dict(r=[(aus(w), 2.2, 2, .5 * o)]), stoss=dict(r=[(aus(w), 20)]), von=.25 * o); h = .44 if not o else .36; RR = lambda v, o=o: (.100 if not o else .118) * (.36 + .78 * np.sin(np.pi * np.clip(v * .80 + .06, 0, 1)))
        nn = je(voll=15, pc=12, q=7); m = kelchblatt(w, 2.02, h, RR, 1.05 if not o else .92, '#e8d6b4', '#fffaf0', .35, .10 * o, .05, je(voll=.011, pc=.011, q=.0), nn, nn, i, 'knochen', wel=.002); rip = rohr([ri(w, RR(v) * 1.0 + .010 + (.35 * h * .34 * max(0, (v - .66) / .34) ** 1.7) + .10 * o * h * v ** 1.5, 2.02 + h * v) for v in np.linspace(.04, .92, je(voll=12, pc=9, q=5))], lambda t: .0065 * (1 - .7 * t), 6, 'metall', GO, 1.0)
        a.teil(gl(m, .35) + rip, k)
    a.kn('Stein', (0, 2.26, 0), auf=dict(t=(0, .045, 0), s0=1, s=1.12), ruhe=dict(t=[((0, .008, 0), 2, 0)]), dreh=((0, 1, 0), .06, .5, 1.4, 3), stoss=dict(s=1.25)); a.teil(tropfenstein(.062, .36, 8, ('#0a70d8', '#a0ecff'), 4).t(0, 2.27, 0) + schein((0, 2.28, 0), .20, '#2aa8ff', (0, 0, 1)) + schein((0, 2.28, 0), .20, '#2aa8ff', (1, 0, 0)), 'Stein')
    # Heiligenschein: Reif mit zwölf Strahlen
    a.kn('Schein', (0, 2.36, 0), auf=dict(t=(0, .03, 0), s0=.62, s=1.05), ruhe=dict(r=[((1, 0, 0), 5, 2, 0), ((0, 0, 1), 5, 2, .25)]), dreh=((0, 1, 0), .05, .35, .8, 2), stoss=dict(s=1.35)); a.teil((me(torus(.200, .0075, 48, 8, stoff='metall', c=GO), GO) + sum(me(dorn([ri(i * TAU / 12, .20), ri(i * TAU / 12, .245 + .03 * (i % 2 == 0))], .010, .001, 6, 'metall', (GO, '#fff4c8'), 1, rille=0), '#ffffff') + (tropfenstein(.012, .038, 6, ('#1a8ae0', '#c8f6ff'), i).t(*ri(i * TAU / 12, .20)) if i % 3 == 0 else M()) for i in range(12))).t(0, 2.36, 0), 'Schein')


@stab('Knochen', 'Knochenstab', '#ff4a3a', note='Wirbelsäule eines Drakenjungen, gekrönt von seinem Schädel. Die Augenhöhlen glimmen, beim Einrasten reißt er das Maul auf und die Rippen spreizen sich.')
def _(a):
    BE, B2 = '#efe2c4', '#b89a6c'; pr = [(.096, -.60), (.108, -.44), (.120, -.20), (.112, .06), (.096, .24), (.088, .34)]; R = rad(pr); a += schaft(pr, 'knochen', B2, 32) + wickel(-.42, .20, R, .070, .015, 'leder', '#3a2420', naht='#c8a070') + kreuzband(-.38, .16, lambda y: R(y) + .020, 1.0, .008, 'seil', '#e8d8b0')
    a += ringe(-.45, .112, .018, .022, '#7a5a3a', stoff='horn', art='rund', g=.3) + ringe(.235, .104, .018, .022, '#7a5a3a', stoff='horn', art='rund', g=.3)
    # Knauf: Gelenkkopf mit Blutstein
    a += gl(dreh(spline([(.088, -.52), (.120, -.57), (.128, -.63), (.100, -.70), (0, -.735)][::-1], 4), 32, 'knochen', BE, mod=lambda w, y: 1 + .10 * np.cos(2 * w) + .03 * np.cos(5 * w)), .15) + auge_stein((0, -.722, 0), (0, -1, 0), .040, ('#a0101a', '#ff8070'), SCH, 10)
    # Wirbel, jeder mit eigenem Knochen (die Säule atmet)
    kn = 'Stab'; n = 9
    for i in range(n):
        y = .36 + i * .168; s = 1.0 - .034 * i; k = a.kn(f'Wirbel{i}', (0, y, 0), kn, ruhe=dict(r=[((0, 1, 0), 1.6, 2, i * .11), ((1, 0, 0), .5, 2, i * .11)]), auf=dict(t=(0, .003, 0)), stoss=dict(r=[((0, 1, 0), 5 * (-1) ** i)], t=(0, .004, 0))); kn = k
        m = dreh(spline([(.050, -.012), (.078, .0), (.080, .022), (.058, .052), (.052, .080), (.060, .106), (.078, .132), (.074, .148), (.046, .156)], je(voll=4, pc=3, q=1)), 26, 'knochen', BE, mod=lambda w, y: 1 + .07 * np.cos(2 * w)); m = m + dreh([(.050, .150), (.058, .158), (.050, .170)], 20, 'horn', '#8a5a40', hart=120)
        m = m + dorn(kurve([(0, .06, .05), (0, .075, .105), (0, .125, .150)]), .026, .004, 9, 'knochen', (BE, '#fffaf0'), 3, seed=i, rille=.05) + sum(dorn(kurve([(q * .050, .065, 0), (q * .100, .060, -.012), (q * .135, .090, -.030)]), .021, .005, 8, 'knochen', (BE, '#fffaf0'), 3, seed=i * 3 + q + 1, rille=.05) for q in (1, -1)); a.teil(gl(m.s_(s).t(0, y, 0), .12), k)
        if i in (1, 3, 5): a.teil(rune(['sigma', 'blitz', 'emm'][i // 2], .062, .0055, '#ff2a18').r(0, 180, 0).t(0, y + .075 * s, -.056 * s), k)
        # Rippen an den oberen Wirbeln
        if i >= 6:
            for q in (1, -1): p = A3(q * .046 * s, y + .10, -.01); rk = a.kn(f'Rippe{i}{"r" if q > 0 else "l"}', p, k, auf=dict(r=[((0, 0, 1), -q * 20), ((0, 1, 0), -q * 24)]), ruhe=dict(r=[((0, 1, 0), 3 * q, 3, i * .2)]), stoss=dict(r=[((0, 0, 1), -q * 18)]), von=.15 * (i - 6)); a.teil(gl(dorn(kurve([p, p + A3(q * .070, .035, -.015), p + A3(q * .092, .075, -.070), p + A3(q * .060, .110, -.130), p + A3(q * .018, .130, -.150)]), .019, .004, 9, 'knochen', (BE, '#fffaf0'), 3, seed=i + 40, rille=.04), .12), rk)
    # Schädel: blickt nach +y, Oberseite nach +z
    top = kn; hk = a.kn('Schaedel', (0, 1.90, 0), top, ruhe=dict(r=[((1, 0, 0), 1.6, 2, .1), ((0, 0, 1), 1.2, 3, 0)]), auf=dict(r=[((1, 0, 0), 9)]), stoss=dict(r=[((1, 0, 0), -16)], t=(0, .02, 0)))
    B = lambda *p: A3(*p)
    def f(P):
        Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); k = sdf.smin(sdf.ellipsoid(Q, B(0, 2.02, .030), B(.112, .130, .092)), sdf.cone(Q, B(0, 2.06, .030), B(0, 2.42, .010), .080, .042), .05); k = sdf.smin(k, sdf.cone(Q, B(.078, 2.03, .015), B(.056, 2.22, -.006), .030, .018), .030); k = sdf.smin(k, sdf.cone(Q, B(.060, 2.13, .085), B(.085, 2.02, .098), .020, .012), .025)
        k = sdf.smax(k, -sdf.ellipsoid(Q, B(.092, 2.13, .045), B(.044, .054, .042)), .012); k = sdf.smax(k, -sdf.ellipsoid(Q, B(.022, 2.42, .050), B(.013, .032, .022)), .008); k = sdf.smax(k, -sdf.ellipsoid(Q, B(0, 2.18, -.060), B(.052, .24, .050)), .02); return k + .0022 * np.sin(Q[:, 1] * 60) * np.sin(Q[:, 0] * 48 + Q[:, 2] * 40)
    m = weichform(f, (-.18, 1.84, -.12), (.18, 2.52, .17), .0075, 9000, 'atlas', BE, 'knochen', pc=.55, q=.13); m.C = m.C * misch('#a07a50', '#ffffff', np.clip((m.P[:, 1] - 1.9) / .4 + .3 * m.N[:, 2], 0, 1)); a.teil(gl(m, .14), hk)
    for q in (1, -1):
        a.teil(gl(dorn(kurve([(q * .070, 1.99, .085), (q * .120, 1.93, .125), (q * .150, 1.82, .130), (q * .140, 1.70, .100)]), .030, .003, 13, 'horn', ('#5a3a28', '#e8d8b8'), 4, seed=6, rille=.10), .25), hk); a.teil(gl(dorn(kurve([(q * .100, 1.97, .035), (q * .145, 1.91, .045), (q * .160, 1.84, .035)]), .017, .002, 9, 'horn', ('#5a3a28', '#e8d8b8'), 3, seed=7, rille=.08), .25), hk)
        a.teil(kugel(.019, 14, 'weiss', '#ff3018').stoff('leucht').t(q * .064, 2.130, .044), hk); a.teil(flammen((q * .070, 2.13, .05), (q * .9, -.55, .7), .13, .055, '#ff4a18', 2, .02, 5 + q), hk)
        for i in range(7): y = 2.20 + i * .034; a.teil(gl(dorn([(q * (.052 - .0035 * i), y, .002), (q * (.054 - .0035 * i), y + .004, -.036 - .012 * (i in (4, 5)))], .0085, .001, 6, 'knochen', ('#f0e4c8', '#fffdf4'), 1, seed=i, rille=0), .2), hk)
    kk = a.kn('Kiefer', (0, 1.985, -.012), hk, auf=dict(r=[((1, 0, 0), -30)]), ruhe=dict(r=[((1, 0, 0), -2.0, 2, .1)]), stoss=dict(r=[((1, 0, 0), -14)]), extra={'Zeichnen': lambda p: dict(r=[((1, 0, 0), -5 * np.abs(np.sin(TAU * p * 3)))])})
    for q in (1, -1):
        a.teil(gl(dorn(kurve([(q * .076, 1.975, .0), (q * .074, 2.08, -.050), (q * .052, 2.24, -.062), (q * .026, 2.40, -.048)]), .024, .012, 11, 'knochen', (BE, '#fffaf0'), 4, seed=12, rille=.05), .14), kk)
        for i in range(6): y = 2.21 + i * .034; a.teil(gl(dorn([(q * (.054 - .0042 * i), y, -.052), (q * (.053 - .0042 * i), y + .004, -.018 + .006 * (i in (4,)))], .0075, .001, 6, 'knochen', ('#f0e4c8', '#fffdf4'), 1, seed=i, rille=0), .2), kk)
    a.teil(gl(kugel(.030, 14, 'knochen', BE).s_(1.1, 1, .8).t(0, 2.41, -.050), .14), kk)
    # Blutkristall im Rachen
    ck = a.kn('Kristall', (0, 2.30, -.028), hk, auf=dict(t=(0, .11, -.010), s0=.72, s=1.15), dreh=((0, 1, 0), .08, .5, 1.4, 3), stoss=dict(s=1.3)); a.teil(tropfenstein(.040, .24, 7, ('#a00a10', '#ff6a50'), 9).t(0, 2.31, -.028) + schein((0, 2.33, -.028), .15, '#ff2a14', (0, 1, 0)) + schein((0, 2.33, -.028), .15, '#ff2a14', (1, 0, 0)), ck)
