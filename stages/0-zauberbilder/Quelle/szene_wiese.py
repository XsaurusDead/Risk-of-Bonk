"""Zwei Wiesen: die Windmühle am Bach und das Bauernhaus am See."""
from dinge import *


def vorn(s, hoehe, unten, oben, farben, saat=0, x1=.80, luecke=None):
    """Hohes Gras und Blumen an der vorderen Kante des Bodens: rahmt das Bild wie bei einem gemalten Vordergrund."""
    q = np.random.default_rng(saat)
    for reihe, n, tief, vor in ((0, je(22, 22, 13), 0, -.060), (1, je(20, 20, 10), .062, -.026), (2, je(18, 18, 9), .120, -.022)):   # Reihe 1 und 2 stehen auf der Böschung darunter
        for i in range(n):
            x = -x1 + 2 * x1 * (i + q.uniform(.2, .8)) / n; z = vor + q.uniform(-.012, .008) * (reihe == 0); y = float(hoehe(x, -.03)) - .012 - tief; h = q.uniform(.75, 1.25) * (.7 + .6 * abs(x) / x1) * (.6 if luecke is not None and abs(x - luecke) < .12 else 1) * (1.0 if reihe == 0 else .80); m, W = halme(je(30, 24, 22), saat + i + 40 * reihe, (.06 * h, .15 * h), je(.050, .050, .075), unten, oben, .0026); s.dazu(m.t(x, y, z), 0, WIND, q.random(), np.clip(W * .55, 0, 1), w=1.2, starr=True, nur=None if reihe == 1 else ('voll', 'pc', 'q'))
            if i % je(2, 2, 4) == 0: b = blume(q.uniform(.085, .135) * h, farben[(i // 2 + reihe) % len(farben)], r=.017, saat=i + 9 * reihe); W = np.clip((b.P[:, 1] + .01) / .16, 0, 1) * .55; s.dazu(b.t(x + q.uniform(-.02, .02), y + .006, z + .012 * (reihe == 0) + .004), 0, WIND, q.random(), W, w=1.6, nur=None if reihe == 1 else ('voll', 'pc', 'q'))


def baue_muehle():
    s = Szene('Muehle', 'Mühle am Klarbach', 1.3, .95, 1.5, sonne=[-.55, .75, .5], licht='#fff1cf', schatten='#5a6f9c', himmel='#9cc4ee', nebel='#cfe2ee', dunst=.45, rand=.25, art=0, hell=1.0); q = np.random.default_rng(4)
    himmel(s, [(-.6, '#dfe8d8'), (-.1, '#f6ecd2'), (.12, '#bfe0f2'), (.45, '#6db2ea'), (1.1, '#3f86d6')]); wolkenzug(s, [(-.5, .27, -1.15, .95, .014, 3), (.35, .34, -1.2, 1.25, .010, 5), (.95, .20, -1.25, .75, .008, 8), (-1.1, .16, -1.28, .7, .007, 9)])
    bx = lambda z: -.06 + .20 * np.sin(z * 5.2 + .8) * (1 + .5 * z) + .10 * z   # Bachlauf
    def hoehe(x, z):
        x = np.asarray(x, float); z = np.asarray(z, float); h = -.36 + .055 * np.sin(x * 4.2 + z * 3) + .035 * np.sin(x * 9 + 1.3 - z * 5) + .16 * stufe(-z, .45, 1.25) + .10 * np.exp(-((x - .34) / .22) ** 2 - ((z + .82) / .24) ** 2); b = 1 - stufe(np.abs(x - bx(z)), .018, .085 - .03 * np.clip(-z, 0, 1)); return h - .038 * b
    def boden(P, N):
        x, z = P[:, 0], P[:, 2]; c = mix('#4f8f38', '#a2c850', stufe(rausch(P, 9, 2, 3) + .3 * N[:, 0], -.7, .7)); f = stufe(-z, .7, .95); st = .5 + .5 * np.sin(x * 60 + z * 22); feld = np.where((np.sin(x * 5 + 1) > 0)[:, None], mix('#e0c45a', '#c69a3a', st), mix('#7fb548', '#5f9a3c', st)); c = c * (1 - f[:, None] * .75) + feld * f[:, None] * .75; b = 1 - stufe(np.abs(x - bx(z)), .03, .055); c = mix(c, '#b99a68', b * .8); weg = np.exp(-((x - (.40 + .10 * np.sin(z * 6))) / .018) ** 2) * stufe(z, -.8, -.7); return mix(c, '#d8bd84', weg)
    s.dazu(land(lambda u, v: np.stack([(u * 2 - 1) * (1.0 + 1.9 * (1 - v)), hoehe((u * 2 - 1) * (1.0 + 1.9 * (1 - v)), -1.25 + 1.22 * v), -1.25 + 1.22 * v], -1), 190, 90, boden), w=1.6)
    X_ = np.linspace(-1.0, 1.0, je(151, 61, 31)); s.dazu(rand_(np.stack([X_, hoehe(X_, 0 * X_ - .03) + .001, 0 * X_ - .029], 1), 0, '#6a9a3e'), starr=True, beid=True); vorn(s, hoehe, '#3a7a34', '#b8dc62', ['#ff6a5a', '#fff4e0', '#ffd24a', '#b88aff'], 5, luecke=float(bx(-.05)))
    for z0, y0, a, c1, c2, sa in ((-1.33, -.06, .09, '#8fb0c8', '#bcd0d8', 4), (-1.27, -.15, .06, '#7aa888', '#a8c89a', 6)): s.dazu(land(lambda u, v: np.stack([(u * 2 - 1) * 3.4, (y0 + a * (rausch(np.stack([u * 5.7, 0 * u, 0 * u], -1), 3, sa, 3))) * (1 - v) - .7 * v, 0 * u + z0], -1), 100, 3, lambda P, N: mix(c1, c2, stufe(P[:, 1], y0 - .12, y0 + a))), w=.6, beid=True)
    # Bach mit Steinen und Steg
    s.dazu(land(lambda u, v: np.stack([bx(-1.2 + 1.15 * v) + (u - .5) * (.055 + .055 * v), hoehe(bx(-1.2 + 1.15 * v), -1.2 + 1.15 * v) + .016 + 0 * u, -1.2 + 1.15 * v], -1), 5, 60, '#3f8fc0'), art=FLUSS, q=0, g=.55, w=1.5)
    for i in range(16): z = q.uniform(-.75, -.10); s.dazu(fels(q.uniform(.012, .026), i, '#a8a298', ziel=300, moos='#7a9a50').t(bx(z) + q.choice([-1, 1]) * q.uniform(.040, .060), hoehe(bx(z) + .05, z) + .004, z), w=.8)
    zb = -.40; xb = float(bx(zb)); yb = float(hoehe(xb, zb)) + .052; br = M()
    for i in range(11): t = (i - 5) / 5; br += quader(.0145, .006, .075, f=.0015, c=['#a87844', '#8f6236', '#b98a52'][i % 3]).r(0, 0, -t * 14).t(t * .088, .018 * (1 - t * t), 0)
    for zz in (-.034, .034):
        g_ = lambda x: .018 * (1 - (x / .088) ** 2); br += rohr([(x, g_(x) + .036, zz) for x in np.linspace(-.095, .095, 9)], .0034, 7, c='#8a5c32')
        for x in (-.085, -.03, .03, .085): br += stab((x, g_(x) - .02, zz), (x, g_(x) + .040, zz), .0036, '#7a5028', 7)
    s.dazu(br.r(0, -8, 0).t(xb, yb - .02, zb), w=1.6)
    # Mühle
    X, Z = .34, -.80; Y = float(hoehe(X, Z)); r0, h = .088, .27; prof = lambda y: np.interp(y, [0, .02, h], [r0 * 1.12, r0, r0 * .70])
    t = gitter(lambda u, v: np.stack([np.cos(u * TAU) * prof(v * h), v * h, -np.sin(u * TAU) * prof(v * h)], -1), 40, 20, lambda P, N: mix('#c9b797', '#fbf3e0', stufe(P[:, 1], -.01, .09)), um=False); s.dazu(t.t(X, Y - .01, Z), art=MAUER, w=1.2)
    k = dreh([(r0 * .82, h - .006), (r0 * .86, h + .010), (r0 * .72, h + .050), (r0 * .40, h + .082), (.006, h + .098), (0, h + .10)], 32, c='#a5472e', hart=70); s.dazu(k.t(X, Y - .01, Z), art=SCHINDEL, w=1.2); s.dazu(kugel(.008, (X, Y + h + .096, Z), '#f0c060', 10, 8))
    gal = M(); a = np.linspace(0, TAU, 25)[:-1]; R1 = r0 * 1.22; yg = .098
    for i in range(24): c, si = np.cos(a[i]), np.sin(a[i]); gal += quader(.036, .005, .024, f=.001, c=['#9a6a3a', '#84582e'][i % 2]).r(0, -np.degrees(a[i]), 0).t(c * (R1 - .012), yg, si * (R1 - .012)); gal += stab((c * R1, yg, si * R1), (c * R1, yg + .032, si * R1), .0020, '#7a4e28', 5) if i % 2 == 0 else M(); gal += stab((c * r0 * .92, yg - .035, si * r0 * .92), (c * R1 * .97, yg - .003, si * R1 * .97), .003, '#6a4222', 5) if i % 3 == 0 else M()
    gal += rohr(np.stack([np.cos(np.linspace(0, TAU, 37)) * R1, 0 * np.linspace(0, TAU, 37) + yg + .032, np.sin(np.linspace(0, TAU, 37)) * R1], 1), .0024, 6, geschlossen=True, c='#8a5a30'); s.dazu(gal.t(X, Y, Z), w=1.4)
    for yy, xx, b_, hh, c in ((.0, -.012, .016, .040, '#6a3f22'), (.150, .018, .010, .018, '#ffd27a'), (.205, -.016, .009, .016, '#ffd27a'), (.150, -.05, .009, .017, '#ffd27a')):
        rr = float(prof(yy + .02)); ang = np.arcsin(xx / rr); p = V(X + np.sin(ang) * rr, Y + yy, Z + np.cos(ang) * rr); f_ = bogenform(b_, hh * .6); w_ = 0 if c.startswith('#6') else 1; s.dazu(flach(f_, c, .003).r(0, np.degrees(ang), 0).t(*p), art=FENSTER if w_ else FEST, p=yy * 3, w=3, starr=True); s.dazu((rohr(np.c_[np.vstack([f_, f_[:1]]), np.full(len(f_) + 1, .004)], .0028, 6, geschlossen=True, c='#8a6238') + (quader(.0016, hh, .002, f=0, c='#6a4222').t(0, hh * .55, .005) if w_ else M())).r(0, np.degrees(ang), 0).t(*p), w=1.4)
    N0 = V(X - .012, Y + h + .030, Z + r0 * .94); s.dazu(stab((X, Y + h + .030, Z), N0 + V(0, 0, .012), .010, '#6a4222', 10)); W = s.teil('Fluegelrad', N0, [('d', 2, -.55)]); fl = dreh([(0, 0), (.014, .002), (.016, .010), (.008, .018), (0, .020)], 14, c='#7a4e28').r(90, 0, 0)
    for i in range(4):
        g_ = balkenstueck((0, .0, .004), (0, .225, .004), .0075, '#7a4e28', i)
        if je(0, 0, 1) == 1: fl += (klotz(.012, .230, .010, '#7a4e28').t(0, .112, .004) + zwei(flach(recht2d(.052, .166), '#f0dfc0', .0075).t(.021, .138, 0)) + sum(flach(recht2d(.052, .005), '#a87c4a', .0085).t(.021, y, 0) for y in (.07, .115, .16, .205))).r(0, 0, i * 90 + 20); continue
        for j in range(13): y = .050 + j * .0142; g_ += quader(.050, .0024, .0026, f=0, c='#a87c4a').t(.017, y, .006)
        for xx in (-.007, .017, .041): g_ += stab((xx, .048, .0065), (xx, .222, .0065), .0014, '#a87c4a', 5)
        g_ += zwei(gitter(lambda u, v: np.stack([-.004 + u * .044, .056 + v * .160, .0088 + .004 * np.sin(u * 3.1) * np.sin(v * 3.1)], -1), 6, 12, lambda P, N: mix('#f6ead0', '#e2c9a0', .5 + .5 * np.sin(P[:, 1] * 230)), um=False)); fl += g_.r(0, 0, i * 90 + 20)
    s.dazu(fl.t(*N0), W, w=3.0, beid=True, starr=je(0, 0, 1) == 1)
    # Schafe: zwei grasen, eins wandert
    for i, (x, z, k, d) in enumerate(((-.36, -.46, 1.0, -20), (-.20, -.64, .85, 200), (.17, -.30, 1.05, 160))): schaf(s, f'Schaf{i}', x, float(hoehe(x, z)), z, k, d, i, versatz=i * .37, gang=[('k', 40, .1, 1, [[0, 0, 0, 0, 0, 0, 0, 1], [9, 0, 0, 0, 0, 0, 0, 1], [14, .03, .002, .0, 0, 0, 0, 1], [28, .03, .002, 0, 0, 0, 0, 1], [33, 0, 0, 0, 0, 0, 0, 1], [40, 0, 0, 0, 0, 0, 0, 1]])] if i == 2 else [('s', 5, .012, .23, i * .3)])
    # Bäume, Zaun, Blumen
    frei = lambda x, z: abs(x - bx(z)) < .06 or (abs(x - X) < .14 and abs(z - Z) < .14)
    for x, z, h_, r_, sa, c in ((-.62, -.72, .13, .095, 1, ('#2f6e3a', '#8cc04e')), (-.44, -.92, .11, .080, 2, ('#3a7a3c', '#a8cc58')), (.66, -.86, .12, .085, 3, ('#2f6e3a', '#7fb84c')), (-.86, -.88, .13, .10, 4, ('#33723c', '#95c452')), (.10, -1.02, .08, .055, 5, ('#3a7a4a', '#9cc860')), (.92, -.95, .12, .09, 6, ('#3a7a3c', '#a0c858')), (.52, -1.05, .07, .05, 7, ('#3a7a4a', '#8cc05a'))):
        y = float(hoehe(x, z)); s.dazu(stamm(h_, h_ * .09, saat=sa).t(x, y, z), w=je(.8, .8, 3.0)); s.dazu(laub(r_, *c, sa, 5000, blaetter=160).t(x, y + h_ + r_ * .45, z), art=WIND, p=sa / 8, q=.35, w=je(.9, 1.0, 2.6))
    y = float(hoehe(-.60, -.17)); s.dazu(stamm(.78, .034, '#7a5636', 7, 11, .10).t(-.64, y - .06, -.21), w=je(1.2, 1.2, 3.0))   # Apfelbaum vorn links rahmt das Bild
    for i, (x, yy, z, r_) in enumerate(((-.64, .37, -.21, .165), (-.44, .39, -.25, .12), (-.82, .30, -.23, .14), (-.34, .46, -.23, .09))):
        s.dazu(laub(r_, '#2c6a34', '#94c84a', 20 + i, 7000, blaetter=300).t(x, yy, z), art=WIND, p=i / 5, q=.5, w=je(1.1, 1.1, 2.0))
        for j in range(7): a = j * 2.4; p = V(x + np.cos(a) * r_ * .72, yy - r_ * (.35 + .4 * ((j * 7) % 5) / 5), z + r_ * (.35 + .3 * abs(np.sin(a)))); s.dazu(kugel(.0105, (0, 0, 0), lambda P, N: mix('#c8281e', '#ffb040', stufe(N[:, 0] + N[:, 1], .2, 1.4)), 10, 8).t(*p) + stab(p + V(0, .009, 0), p + V(.001, .016, 0), .0009, '#5a3a20', 4), art=WIND, p=i / 5, q=.5, w=1.4)
    za = M(); L = [(x, float(hoehe(x, -.24 - .10 * np.sin(x * 4))), -.24 - .10 * np.sin(x * 4)) for x in np.linspace(.26, .92, 8)]
    for i, p in enumerate(L):
        za += balkenstueck(V(*p) - V(0, .02, 0), V(*p) + V(.002 * (i % 3 - 1), .088, 0), .013, '#a57a4c', i)
        if i: za += sum(balkenstueck(V(*L[i - 1]) + V(0, hh, .008), V(*p) + V(0, hh + .004 * (i % 2), .008), .0085, '#b98d5a', i * 3 + int(hh * 100)) for hh in (.034, .068))
    s.dazu(za, w=1.2)
    streue(s, 60, (-.75, .75), (-.42, -.05), hoehe, lambda i: halme(16, i, (.022, .055), .035), .5, .6, lambda x, z: abs(x - bx(z)) < .045, 1); streue(s, 44, (-.72, .72), (-.40, -.06), hoehe, lambda i: blume(q.uniform(.030, .060), ['#ff5a4a', '#ffffff', '#6a7aff', '#ffb0d8', '#ffd84a'][i % 5], ['#3a2020', '#ffd84a', '#ffe9a0', '#ffe070', '#a05a20'][i % 5], 6, q.uniform(.008, .013), i), .45, .9, frei, 5)
    # Schwalben und ein Schmetterling
    for i, (a, b_, y, hz) in enumerate(((.42, .20, .16, .085), (.34, .26, .24, -.07))): m, f_ = vogel(1.7); flieger(s, f'Schwalbe{i}', m, f_, ((0, y, -.72), [('o', a, .05, b_, hz, i * .4, 0)]), 3.2 + i * .6, .75)
    m = rohr([(-.006, 0, 0), (0, .0008, 0), (.007, 0, 0)], lambda u: .0012, 6, c='#2a1a14'); f_ = zwei(gitter(lambda u, v: np.stack([(.006 - u * .016) * np.sin(v * 2.6 + .3), 0 * u, .001 + v * .015], -1), 4, 5, lambda P, N: mix('#ffb238', '#e0561e', stufe(P[:, 2], .004, .015)))); flieger(s, 'Falter', m, f_, ((.05, -.24, -.18), [('o', .16, .03, .05, .05, .2, 0), ('s', 1, .02, .6, 0)]), 4.4, 1.0)
    rahmen(s, 'wiese', 'Mühle am Klarbach', '#2c5a34', '#8fe07a'); return s


def baue_see():
    s = Szene('See', 'Abend am Schwanensee', 1.3, .95, 1.5, sonne=[.62, .38, .55], licht='#ffd9a0', schatten='#4c4a86', himmel='#e89a78', nebel='#f0b48e', dunst=.42, rand=.45, art=0, hell=1.0); q = np.random.default_rng(9)
    himmel(s, [(-.6, '#8a6a9a'), (-.12, '#ffd08a'), (.08, '#ffae74'), (.32, '#d97a96'), (.62, '#7a68b8'), (1.1, '#3f4a96')]); wolkenzug(s, [(-.3, .28, -1.2, 1.1, .008, 13, '#a86a9a', '#ffd9b0'), (.8, .36, -1.22, 1.3, .006, 15, '#9a66a6', '#ffc8a8'), (-1.1, .20, -1.25, .8, .007, 17, '#b87a96', '#ffe0b8')])
    so = V(.36, -.02, -1.36); s.dazu(kugel(.085, so, '#ffe9a8', 28, 18), art=GLUT, starr=L.stufe != 'voll'); [s.dazu(gitter(lambda u, v, r0=r0: np.stack([np.cos(u * TAU) * (r0 + .04 * v), np.sin(u * TAU) * (r0 + .04 * v), 0 * v - .01], -1), 36, 1, c).t(*so), art=GLUT) for r0, c in ((.086, '#ffd08a'), (.126, '#ffbe80'))]
    WY = -.345   # Wasserspiegel
    for z0, y0, a, f_, c1, c2, sa in ((-1.32, .02, .20, 5, '#7a6aa8', '#e0a0a8', 4), (-1.24, -.10, .13, 6, '#5a5590', '#c08a9c', 7)): s.dazu(land(lambda u, v: np.stack([(u * 2 - 1) * 3.4, (y0 + a * (1 - 1.5 * np.abs(rausch(np.stack([u * 5.7, 0 * u, 0 * u], -1), f_ * .5, sa, 4)))) * (1 - v) - .5 * v, z0 + .1 * v + .03 * rausch(np.stack([u * 5.7, v * 2, 0 * u], -1), 8, sa, 2)], -1), 156, 7, lambda P, N: mix(c1, c2, stufe(P[:, 1], -.2, y0 + a))), w=.7, beid=True)
    ufer = lambda x: -.62 - .22 * np.sin(x * 2.1 + .6) + .05 * np.sin(x * 7)
    def hoehe(x, z):
        x = np.asarray(x, float); z = np.asarray(z, float); hin = stufe(-(z - ufer(x)), .0, .10) * .055 + .16 * stufe(-z, .75, 1.25); vo = stufe(z, -.20, -.05) * .035 + stufe(z, -.34, -.05) * .085 * stufe(np.abs(x + .02), .22, .62); re = .10 * stufe(x, .45, .75) * stufe(-z, .1, .5); return WY - .030 + hin + vo + re + .008 * np.sin(x * 21 + z * 13)
    def boden(P, N): x, y, z = P.T; c = mix('#4a6a3c', '#b8a850', stufe(rausch(P, 9, 2, 3), -.7, .7)); return mix(c, '#c8a070', 1 - stufe(y, WY - .005, WY + .022))
    s.dazu(land(lambda u, v: np.stack([(u * 2 - 1) * (1.0 + 1.9 * (1 - v)), hoehe((u * 2 - 1) * (1.0 + 1.9 * (1 - v)), -1.22 + 1.19 * v), -1.22 + 1.19 * v], -1), 190, 80, boden), w=1.4)
    X_ = np.linspace(-1.0, 1.0, je(151, 61, 31)); s.dazu(rand_(np.stack([X_, np.maximum(hoehe(X_, 0 * X_ - .03), WY) + .001, 0 * X_ - .029], 1), 0, '#7a7a42'), starr=True, beid=True); vorn(s, hoehe, '#4a6a34', '#e8c25a', ['#ff8a6a', '#ffe0a0', '#e07ab8'], 25)
    s.dazu(land(lambda u, v: np.stack([(u * 2 - 1) * 1.5, WY + .003 * np.sin(u * 60 + v * 20) * np.sin(v * 34), -1.05 + 1.0 * v], -1), 70, 40, lambda P, N: mix(mix('#3a5f96', '#c88a9a', stufe(-P[:, 2], .3, .95)), '#ffd08a', np.exp(-((P[:, 0] - .36 - (P[:, 2] + 1) * -.10) / .07) ** 2) * .8)), art=FLUSS, q=1, g=.6, w=1.0)
    # Bauernhaus: Fachwerk, Reetdach, Schornstein
    HX, HZ = -.30, -.80; HY = float(hoehe(HX, HZ)) - .004; b, t_, h = .135, .085, .095; A = lambda m: m.r(0, 24, 0).t(HX, HY, HZ); w = kiste((-b, 0, -t_), (b, h, t_), '#f6e6c8', .003)
    gi = np.array([[-t_, h], [t_, h], [0, h + .115]]); w += flach(np.c_[gi[:, 0], gi[:, 1]], '#f6e6c8').r(0, 90, 0).t(b, 0, 0) + flach(np.c_[-gi[:, 0], gi[:, 1]], '#f6e6c8').r(0, -90, 0).t(-b, 0, 0); s.dazu(A(streu(w, .1, 40)), w=1.0); s.dazu(A(kiste((-b - .006, -.03, -t_ - .006), (b + .006, .018, t_ + .006), '#9a92a0', .003)), art=MAUER)
    fw = M(); D = '#5a3820'
    for x in np.linspace(-b, b, 6): fw += balkenstueck((x, .012, t_), (x, h, t_), .0095, D, int(x * 1e3) % 97)
    for y in (.016, .056, h): fw += balkenstueck((-b, y, t_ + .001), (b, y, t_ + .001), .0095, D, int(y * 900)) + balkenstueck((b + .001, y, -t_), (b + .001, y, t_), .0095, D, int(y * 700))
    for z in (-t_, -.03, .03, t_): fw += balkenstueck((b, .012, z), (b, h + (.115 * (1 - abs(z) / t_)), z), .0095, D, int(z * 999) % 89)
    fw += balkenstueck((-b, .02, t_ + .002), (-b * .6, .054, t_ + .002), .007, D) + balkenstueck((b * .6, .054, t_ + .002), (b, .02, t_ + .002), .007, D) + balkenstueck((b + .002, h, -.05), (b + .002, h + .06, 0), .007, D) + balkenstueck((b + .002, h, .05), (b + .002, h + .06, 0), .007, D); s.dazu(A(fw), w=1.5)
    def dachf(sgn):
        def fn(u, v): x = (u * 2 - 1) * (b + .030); k = v; y = h - .018 + (.147 - .012 * np.sin(k * np.pi)) * k + .0040 * np.abs(np.sin(u * 95 + 4 * np.sin(k * 9))) * (1 - k * .3) + .010 * (np.floor(k * 6) % 2 == 0) * 0; return np.stack([x, y + .014, sgn * ((t_ + .030) * (1 - k) + .0012)], -1)
        return faerbe(gitter(fn, 110, 16, '#ffffff', um=sgn < 0), lambda P, N, C: mix('#8a5e34', '#e0b468', stufe(np.sin(P[:, 0] * 900 + 6 * rausch(P, 60, 2)) + 5 * (P[:, 1] - h), -1, 1.6)))
    dd = dachf(1) + dachf(-1)
    if dd.N[: len(dd.N) // 2, 1].mean() < 0: dd.F = dd.F[:, ::-1]; dd.N = -dd.N
    s.dazu(A(dd), w=1.5); s.dazu(A(rohr(np.array([(x, h + .143 + .003 * np.sin(x * 90), 0) for x in np.linspace(-b - .033, b + .033, 20)]), .013, 9, c='#a8743c') + sum(stab((x, h + .150, -.014), (x + .012, h + .150, .014), .0016, '#6a4424', 5) for x in np.linspace(-b, b, 14))), w=1.2)
    s.dazu(A(zwei(flach(np.array([[-t_ - .03, h - .004], [t_ + .03, h - .004], [0, h + .143]]) * [1, 1], '#7a5230')).r(0, 90, 0).t(b + .029, 0, 0)), w=.1) if False else None
    SX, SZ = -.075, -.012; s.dazu(A(kiste((SX - .017, h + .06, SZ - .017), (SX + .017, h + .200, SZ + .017), '#b8705a', .002)), art=MAUER); s.dazu(A(kiste((SX - .021, h + .196, SZ - .021), (SX + .021, h + .206, SZ + .021), '#c88a70', .002))); sp = A(M(np.array([[SX, h + .21, SZ]]), np.zeros((1, 3)))).P[0]; rauchzug(s, *sp, 9, '#c8a0b0', .034, .42)
    for x, y, bb, hh, p_ in ((-.095, .028, .013, .024, .1), (.02, .028, .013, .024, .5), (.095, .028, .013, .024, .8)):
        fe = flach(recht2d(bb * 2, hh * 1.15), '#ffc860').t(x, y + hh * .75, t_ + .006); s.dazu(A(fe), art=FENSTER, p=p_, w=3, starr=True); ra = sum(quader(*m, .006, f=.001, c='#7a5030').t(x + ox, y + hh * .75 + oy, t_ + .008) for m, ox, oy in (((bb * 2 + .006, .0035), 0, hh * .58), ((bb * 2 + .010, .0045), 0, -hh * .60), ((.0035, hh * 1.2), bb, 0), ((.0035, hh * 1.2), -bb, 0), ((.002, hh * 1.1), 0, 0), ((bb * 2, .002), 0, 0))); ra += quader(bb * 2 + .008, .010, .012, f=.002, c='#8a5a34').t(x, y - .001, t_ + .014)
        for i in range(6): ra += kugel(.0042, (x - bb + i * bb * .4, y + .007, t_ + .015 + .002 * (i % 2)), ['#ff6a5a', '#ff9ab8', '#6aa84a'][i % 3], 7, 5)
        for sx in (-1, 1): ra += quader(.010, hh * 1.2, .003, f=.001, c='#3f7a6a').t(x + sx * (bb + .008), y + hh * .75, t_ + .007)
        s.dazu(A(ra), w=1.4)
    s.dazu(A(flach(bogenform(.015, .036, .5), '#5a7a3a').t(-.038, .012, t_ + .006) + rohr(np.c_[bogenform(.015, .036, .5), np.zeros(13)] + V(-.038, .012, t_ + .007), .003, 6, c='#5a3820') + kugel(.0022, (-.028, .032, t_ + .009), '#f0c060', 7, 5)), w=1.5)
    # Steg mit Laterne, Boot, Schwan mit Küken
    st = M(); L0, L1 = V(-.12, WY + .030, -.66), V(.12, WY + .030, -.40); d = (L1 - L0) / np.linalg.norm(L1 - L0); n_ = V(-d[2], 0, d[0])
    for i in range(20): p = L0 + (L1 - L0) * i / 19; st += quader(.074, .006, .0135, f=.0012, c=['#a8794a', '#8f6438', '#b98a58'][i % 3]).r(0, np.degrees(np.arctan2(d[0], d[2])) + (i % 3 - 1) * 1.5, 0).t(*p)
    for i in (0, 6, 12, 18):
        for k in (-1, 1): p = L0 + (L1 - L0) * i / 19 + n_ * .036 * k; st += stab(p - V(0, .06, 0), p + V(0, .022 if i < 18 else .035, 0), .0052, '#6a4628', 9) + kugel((.006, .003, .006), p + V(0, .022 if i < 18 else .035, 0), '#8a6038', 8, 5)
    s.dazu(st, w=1.5); pl = L1 + n_ * .036; s.dazu(stab(pl, pl + V(0, .125, 0), .0036, '#4a3422', 7) + rohr(spline([pl + V(0, .12, 0), pl + V(.012, .135, 0), pl + V(.032, .128, 0)], 4), .0024, 6, c='#4a3422')); LT = s.teil('Laterne', pl + V(.032, .126, 0), [('s', 5, .10, .33, 0)]); laterne(s, *(pl + V(.032, .124, 0)), .75, .4, LT)
    B0 = V(.24, WY + .004, -.36); T = s.teil('Boot', B0, [('s', 5, .035, .21, 0), ('s', 3, .03, .17, .3), ('s', 1, .004, .25, .1), ('s', 4, .10, .05, 0)]); L_, W_ = .125, .043
    def rumpf(k=1.0, tief=0): 
        def fn(u, v): x = (u * 2 - 1); br_ = W_ * k * (1 - np.abs(x) ** 2.6) ** .7 + .0008; a = (v * 2 - 1) * np.pi / 2; return np.stack([x * L_ * (1 + .06 * np.cos(a)), .026 + .020 * np.abs(x) ** 3 - np.cos(a) * (.040 - tief) * (1 - .35 * np.abs(x) ** 3), np.sin(a) * br_], -1)
        return gitter(fn, 30, 14, lambda P, N: np.where((np.sin(P[:, 1] * 620) > .82)[:, None], lin('#5a2c1c'), mix('#a8482c', '#e07a4a', stufe(P[:, 1], -.01, .04))))
    a_, i_ = rumpf(), rumpf(.90, .005)
    if (a_.N[:, 1].mean() > 0): a_.F = a_.F[:, ::-1]; a_.N = -a_.N
    if (i_.N[:, 1].mean() < 0): i_.F = i_.F[:, ::-1]; i_.N = -i_.N
    bo = a_ + i_.f('#c8a080') + sum(rohr([(x * L_ * 1.0, .0265 + .020 * abs(x) ** 3, sg * (W_ * (1 - abs(x) ** 2.6) ** .7)) for x in np.linspace(-1, 1, 21)], .0032, 7, c='#ffe0a8') for sg in (1, -1)) + sum(quader(.016, .004, .060, f=.001, c='#b98a58').t(x, .014, 0) for x in (-.04, .02)) + sum(stab((-.01, .030, sg * .034), (.045, -.006, sg * .105), .0024, '#c89a60', 7) + kugel((.013, .0016, .007), (.050, -.009, sg * .112), '#c89a60', 9, 5) for sg in (1, -1)); s.dazu(bo.r(0, 28, 0).t(*B0), T, w=2.0, beid=True)
    sw = Ton(.008).ei((0, .012, 0), (.042, .021, .024), '#fffaf4').ei((-.034, .022, 0), (.020, .011, .013), '#fffaf4', dreh=(0, 0, 22)).kette([tuple(p) for p in spline([(.030, .016, 0), (.046, .036, 0), (.036, .062, 0), (.044, .080, 0), (.056, .078, 0)], 4)], np.linspace(.0115, .0060, 17), '#fffaf4').ei((.056, .078, 0), (.0095, .0075, .0070), '#fffaf4'); m = sw.netz(.0030, 5000)
    m += rohr([(.063, .078, 0), (.072, .0745, 0), (.079, .072, 0)], lambda u: .0040 * (1 - u) + .0010, 8, c='#ff8a2a')
    for z in (1, -1):
        m += kugel(.0015, (.060, .0805, z * .0058), '#101010', 7, 5) + kugel((.004, .003, .002), (.0635, .080, z * .0030), '#1a1414', 7, 5)
        for j in range(6): m += gitter(lambda u, v: np.stack([.022 - v * (.058 + .004 * j) , .012 + .006 * j * .6 + .010 * v + .004 * np.sin(u * 3.1), z * (.0225 - .0016 * j + .003 * np.sin(v * 3.1)) + 0 * u], -1) + np.stack([0 * u, (u - .5) * .010 * (1 - v * .5), 0 * u], -1), 3, 8, lambda P, N: mix('#ffffff', '#e8d8e0', stufe(-P[:, 0], -.01, .04)), um=z > 0)
    m = m.s_(1.2); S0 = (-.10, WY + .004, -.36); bahn = [('o', .17, 0, .10, -.022, .1, 0), ('s', 1, .0015, .4, 0)]; T = s.teil('Schwan', S0, bahn); s.dazu(m.r(0, -90, 0).t(*S0), T, w=2.2, beid=True)
    for i in range(2): k = Ton(.004).ei((0, .006, 0), (.013, .009, .010), '#cfc4c0').ei((.011, .018, 0), (.006, .0055, .0055), '#cfc4c0').kap((.006, .010, 0), (.011, .017, 0), .005, .004, '#cfc4c0').netz(.0018, 700) + rohr([(.016, .0175, 0), (.021, .0165, 0)], lambda u: .0018 * (1 - u) + .0004, 5, c='#3a3038'); T = s.teil(f'Kueken{i}', S0, [('o', .17, 0, .10, -.022, .1 + .066 + i * .036, 0), ('s', 1, .002, .9, i * .3)]); s.dazu(k.s_(1.5).r(0, -90, 0).t(*S0), T, w=2.4)
    # Weide rechts, Schilf, Seerosen, Berge
    y = float(hoehe(.62, -.40)); s.dazu(stamm(.40, .030, '#6a4a3a', 5, 3, .16).t(.62, y - .02, -.42), w=je(1.2, 1.2, 3.0))
    for i in range(je(46, 40, 16)): a = i * 2.4; r_ = .16 * (.35 + .65 * ((i * 7) % 11) / 11); x, z = .62 + np.cos(a) * r_ * 1.1, -.42 + np.sin(a) * r_ * .8; yo = .17 - .5 * r_ ** 1.2 * 1.3 + y + .28; l = q.uniform(.20, .36); p = spline([(x - np.cos(a) * r_ * .5, yo, z - np.sin(a) * r_ * .4), (x, yo - .02, z), (x + np.cos(a) * .02, yo - l * .5, z + np.sin(a) * .02), (x + np.cos(a) * .014, yo - l, z)], 4); m = rohr(p, lambda u: .0030 * (1 - .6 * u), 5, c='#7a9a3c'); [m := m + zwei(flach([(0, 0), (.006, -.008), (0, -.026), (-.006, -.008)], mix('#5a8a3a', '#e8d060', V(q.random()))[0] ** .45)).r(0, q.uniform(-60, 60), q.uniform(-40, 40)).t(*p[int(j)]) for j in np.linspace(3, len(p) - 1, je(9, 8, 4))]; s.dazu(m, art=WIND, p=(i % 9) / 9, q=np.clip((yo - m.P[:, 1]) / .3, 0, 1), w=.9, beid=True)
    s.dazu(laub(.15, '#4a6a34', '#d8c858', 31, 7000, (1.2, .6, .9), blaetter=260).t(.62, y + .43, -.42), art=WIND, p=.2, q=.4, w=je(1.0, 1.0, 2.6))
    for i in range(je(26, 24, 8)):
        x = q.choice([q.uniform(-.75, -.30), q.uniform(.34, .72)]); z = q.uniform(-.34, -.10); y = WY - .02; m = M()
        for j in range(je(7, 7, 4)): h_ = q.uniform(.09, .19); ox, oz = q.normal(size=2) * .012; p = spline([(ox, 0, oz), (ox * 1.4, h_ * .6, oz), (ox * 2.6 + .004, h_, oz * 1.4)], 3); m += rohr(p, lambda u: .0019 * (1 - .7 * u), 5, c=['#6a8a3a', '#8a9a48'][j % 2]); m = m + (rohr([p[-1] - V(0, .012, 0), p[-1], p[-1] + V(0, .012, 0)], lambda u: .0042 * np.sin(np.pi * np.clip(u, .06, .94)) + .001, 7, c='#6a3a20') if j % 3 == 0 else M())
        s.dazu(m.t(x, y, z), art=WIND, p=q.random(), q=np.clip(m.P[:, 1] / .19, 0, 1) * .6, w=.8)
    for i in range(je(9, 9, 5)): x, z = q.uniform(-.34, .30), q.uniform(-.30, -.12); a = np.linspace(.25, TAU - .25, 15); rr = q.uniform(.018, .030); s.dazu(flach(np.vstack([[0, 0], np.stack([np.cos(a) * rr, np.sin(a) * rr], 1)]), '#5a8a4a').r(-90, 0, 0).r(0, q.uniform(0, 360), 0).t(x, WY + .005, z), w=.8); (s.dazu(sum(blatt(.013, .0045, .8, 1, '#ffd0e0', 5).f('#ffb8d4').r(-50, 0, 0).r(0, k * 45, 0) for k in range(8)).t(x, WY + .007, z) + kugel(.003, (x, WY + .012, z), '#ffd84a', 7, 5), w=1.2) if i % 3 == 0 else None)
    streue(s, 40, (-.75, .75), (-.16, -.05), hoehe, lambda i: halme(14, i + 60, (.03, .07), .035, '#3a5a34', '#d8b858'), .5, .6)
    for x, z, h_, r_, sa in ((-.62, -.95, .12, .09, 5), (-.05, -1.0, .10, .07, 6), (.30, -1.02, .09, .06, 7), (.55, -.92, .11, .08, 8), (-.80, -.80, .15, .11, 9)): y = float(hoehe(x, z)); s.dazu(stamm(h_, h_ * .09, saat=sa).t(x, y, z), w=je(.6, .6, 3.0)); s.dazu(laub(r_, '#3f5a3c', '#d09a48', sa, 4000, blaetter=100).t(x, y + h_ + r_ * .4, z), art=WIND, p=sa / 9, q=.3, w=je(.8, .8, 2.6))
    for i in range(3): m, f_ = vogel(1.5, '#4a3a5a', '#caa0a0'); flieger(s, f'Vogel{i}', m, f_, ((.0, .20 + i * .03, -.95), [('o', .55, .04, .15, .035, .02 + i * .035, 0)]), 2.2 + i * .3, .6)
    rahmen(s, 'wiese', 'Abend am Schwanensee', '#6a2c3a', '#ffb48a'); return s
