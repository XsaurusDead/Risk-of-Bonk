"""Sechs neue kleine Pyramiden, Außenbau samt Gang. Maße der bisherigen: Grundfläche 24 × 24 m, höchstens 15,3 m hoch, Eingang bei +z (Portal bis z = 13,6),
Durchgang 3 × 2,48 m. Die Halle steht als eigener Baustein <Name>_Halle am selben Ort."""
from kern import *
G = 'Neue Pyramiden'


def portal(a, seed, hp=4., farben=(ST,), cm=ST, seite=OCKER, z1=13.6, D=2.4, zw=1.0, kranzh=.52, blatt=None, schrift=(HELLS, LAPIS), sonne=True, krz=True):
    """Torbau um den Durchgang: zwei Pfeiler, Sturz, Kranzgesims, Flügelsonne, Schwelle."""
    zm = z1 - D / 2
    for s in (-1, 1):
        x = s * (TOR / 2 + zw / 2); a += quaderwand(zw, hp, 6, .9, seed + s, list(farben), cm=cm).t(x, 0, z1) + quaderwand(D, hp, 6, 1., seed + 3 + s, list(farben), cm=seite, fein=.3, grob=True).r(0, s * 90, 0).t(s * (TOR / 2 + zw), 0, zm)
        if nah() and schrift: a += inschrift(.46 * zw, 2.3, seed + 6 + s, None, schrift[0], schrift[1], .02, spalten=True).t(x, 1.75, z1 + .05)
    a += quaderwand(TOR, hp - TH, 2, .9, seed + 10, list(farben), cm=cm).t(0, TH, z1)
    if schrift: a += inschrift(TOR + .2, .40, seed + 11, 8, schrift[0], KARNEOL, .02).t(0, TH + .28, z1 + .06)
    if krz: a += kranz(TOR + 2 * zw, D, kranzh, .18, **({'farben': blatt} if blatt else {})).t(0, hp, zm)
    if sonne: fe, so, fl, fr = fluegelsonne(3.0, .72, .07); a += (fe + fl + fr + so).t(0, 3.38, z1 + .05)
    a += block(TOR + 1.6, .72, 1.0, seed + 15, HELLS, .02, 3, ohne='-y').t(0, -.25, z1 + .45)


def mast(a, x, z, h, c, bild, seed, fw=1.1, fh=2.6):
    """Fahnenmast mit wehendem Tuch."""
    a += rohr([(x, 0, z), (x, h, z)], lambda t: .10 - .04 * t, seg(10, 6, 4), 'eiche', '#c08a56', zu=False) + dreh([(0, h + .34), (.05, h + .10), (.11, h + .04), (.07, h - .04), (0, h - .05)], seg(12, 6, 4), 'metall', GOLD, 1., laengs=False).t(x, 0, z)
    if nah(): a += sum((dreh([(.10, y), (.125, y + .05), (.10, y + .1)], seg(12, 6, 4), 'metall', GOLD, 1., laengs=False).t(x, 0, z) for y in (.25, h * .5, h * .82)), M())
    fahne(a, fw, fh, (x + .06 + fw * .55, h - .25, z + .02), c, bild, seed)


# ================================================================ 1 Stufen: das älteste Grab, sechs Mastabas, blaue Fayence
@modell('PyrStufen', 'Stufenpyramide des ersten Königs', G, stufen=2, ao=0.4, misch=.4, note='Sechs geböschte Stufen, blaue Fayencefelder mit Djed-Bändern, Prozessionstreppe, Feuerschalen auf den Ecken, kreisende Sonnenscheibe im Dachschrein')
def pyr_stufen(a):
    if not fern(): a.ausmisten = alles_behalten
    W = [12., 10.1, 8.3, 6.5, 4.75, 3.05]; HH = [2.9, 2.55, 2.45, 2.40, 2.35, 1.35]; y = 0.; F1 = ['#e8c48e', '#f0d09c', '#dcb27a', '#e4bc84', '#d2a268']; F2 = ['#d8a466', '#e2b276', '#cc9456', '#dcaa6e']
    for i, (w, hh) in enumerate(zip(W, HH)):
        w1 = w - .34; wi = W[i + 1] if i < 5 else 0
        a += rundum(lambda f: boesch(w, w1, hh, [4, 4, 4, 3, 3, 2][i], 1.45, 1100 + i * 7 + f, TOR if i == 0 and f == 0 else 0, TH, farben=[F1, F2][i % 2], f=.045, vor=.075).t(0, y, 0)); a += absatz(w1 + .02, max(wi - .02, .01), y + hh, 'sand' if i < 5 else 'stein', SANDF if i < 5 else HELLS)
        # Gesimsbalken wie versteinerte Rundhölzer, darunter Fayencefeld
        for f in range(4):
            if nah():
                m = rohr([(-w1 - .05, 0, 0), (w1 + .05, 0, 0)], .13, seg(12, 6, 4), 'stein', HELLS, zu=False); n = int(w1 * 2 / .62)
                if S.art in ('voll', 'pc'): m = m + sum((dreh([(.085, 0), (.085, .11), (0, .125)], seg(12, 6, 4), 'stein', '#c8924e', laengs=False).r(90, 0, 0).t((k + .5 - n / 2) * 2 * w1 / n, -.30, -.02) for k in range(n)), M())
                a += m.t(0, y + hh - .02, w1 + .03).r(0, f * 90, 0)
            if i in (1, 3) or i == 0 and f > 0:
                b = 2 * w - 1.6; hb = .86; m = fries(b, hb * .42, 'gold').t(0, hb * .30, .02) + (kacheln(b, hb * .62, int(b / .32), 2, ['#1f8fa8', '#2cbcab', '#2c6fc0', '#38a8c8'], 1150 + i * 5 + f, versatz=.5).t(0, -hb * .55, .02) if nah() else feld4((-b / 2, -hb * .55, .02), (b / 2, -hb * .55, .02), (b / 2, hb * .08, .02), (-b / 2, hb * .08, .02), 'email', '#2796b4', 2, 1, .3))
                if nah(): m = m + sum((zier(b, .07, .09, GOLD).t(0, q, .02) for q in (-hb * .58, hb * .08, hb * .53)), M())
                a += auf_boeschung(m, w, .34 / hh, y + hh * .5, .03).r(0, f * 90, 0) if not (i == 1 and f == 0) else M()
        y += hh
    top = y
    # Prozessionstreppe über dem Portal
    z0, z1, y0 = 12.05, 3.0, 2.9; L = np.hypot(z0 - z1, top - y0); w = np.degrees(np.arctan2(top - y0, z0 - z1)); st = je(voll=44, pc=36, q=18, pcf=8, qf=5)
    for i in range(st): h = (top - y0) / st; dz = (z0 - z1) / st; a += block(2.0, h + .03, dz + .06 if nah() else dz + .3, 1200 + i, HELLS, .016, 2, ohne='-y -z -x +x', fein=.4).t(0, y0 + (i + .5) * h, z0 - (i + .5) * dz)
    for s in (-1, 1):
        a += block(.40, .62, L + .3, 1250 + s, ST, .03, 6, ohne='-y -z', bahn=je(voll=.4, pc=.6)).r(w, 0, 0).t(s * 1.2, (top + y0) / 2 + .06, (z0 + z1) / 2) + (fries(L * .95, .30, 'gold').r(0, s * 90, 0).r(w, 0, 0).t(s * 1.41, (top + y0) / 2 + .06, (z0 + z1) / 2) if nah() else M())
    # Dachschrein: vier Djed-Pfeiler, Baldachin, Sonnenscheibe
    for sx in (-1, 1):
        for sz in (-1, 1): a += djed(1.0, .11, '#2796b4').t(sx * 1.0, top, sz * 1.0) if nah() else rohr([(sx, top, sz), (sx, top + 1.0, sz)], .12, 4 / S.q, 'email', '#2796b4', .3)
    a += block(2.7, .16, 2.7, 1260, HELLS, .02, 2).t(0, top + 1.06, 0)
    so = als_netz(lambda b: b.__iadd__(SCH.drehring(.42, .05, .06, GOLD).r(90, 0, 0) + dreh(spline([(0, .07), (.20, .06), (.38, .02), (.38, -.02), (.20, -.06), (0, -.07)], je(voll=3, pc=1, q=1)), seg(30, 14, 8), 'weiss', '#ffc258').r(90, 0, 0).stoff('sonne') + sum((lochplatte(np.array([(-.05, .46), (.05, .46), (0, .70)]), [], .01, 'metall', GOLD, g=1.).r(0, 0, k * 30) + lochplatte(np.array([(-.05, .46), (.05, .46), (0, .70)]), [], .01, 'metall', GOLD, g=1.).r(0, 180, k * 30) for k in range(12)), M())))
    a.teil(so.t(0, top + 1.72, 0), (0, top + 1.72, 0), dreht(1))
    for sx, sz, i in ((-1, 1, 1), (1, 1, 2), (1, -1, 3), (-1, -1, 4)):   # Feuerschalen auf den Ecken der zweiten Stufe
        x, z = sx * 9.3, sz * 9.3; yb = 2.9 + 2.55
        a += dreh(spline([(0, 0), (.42, 0), (.34, .10), (.24, .35), (.40, .62), (.62, .84), (.60, .92), (.48, .80), (0, .68)], je(voll=3, pc=2, q=1), (1, 5, 6)), seg(24, 10, 6), 'metall', GOLD2, 1., laengs=False).t(x * .97, yb, z * .97); feuer(a, (x * .97, yb + .74, z * .97), .44, 1.05, 1270 + i, funken=1) if nah() else feuer(a, (x * .97, yb + .74, z * .97), .44, 1.05, 1270 + i)
    portal(a, 1280, 4.0, F1, HELLS, OCKER, blatt=('#2796b4', CREME_, TUERKIS, CREME_, LAPIS, CREME_)); a += gang2(1295)
    if nah():
        mast(a, -4.0, 12.9, 6.6, LAPIS, 'djed', 1301); mast(a, 2.9, 12.9, 6.6, TUERKIS, 'ankh', 1302)
        for s in (-1, 1): a += wehe(4.2, .9, .6, 1305 + s).t(s * 7.6, -.03, 12.2) + wehe(5.0, 1.0, .7, 1307 + s).r(0, 90, 0).t(s * 12.2, -.03, s * 2.5)
        a += wehe(6.0, 1.0, .7, 1310).t(1.5, -.03, -12.2)


def djed(h, r, c=GOLD, ringe=4):
    """Djed-Pfeiler: Schaft mit vier Querplatten und Riefen, Fuß y = 0."""
    st, g = lack(c); P = [(0, 0), (r * 1.25, 0), (r * 1.25, h * .05), (r * .92, h * .09), (r * .78, h * .30), (r * .86, h * .56)]; y = .58
    for i in range(ringe): P += [(r * .84, h * y), (r * 1.75, h * (y + .015)), (r * 1.75, h * (y + .055)), (r * .84, h * (y + .07))]; y += .10
    P += [(r * .84, h * .985), (0, h)]; m = dreh(P, seg(22, 10, 6), st, c, g, laengs=False, hart=40)
    return m + (sum((dreh([(r * .90, h * q), (r * 1.02, h * (q + .015)), (r * .90, h * (q + .03))], seg(22, 10, 6), 'metall', GOLD, 1., laengs=False) for q in (.42, .47, .52)), M()) if nah() and c != GOLD else M())


# ================================================================ 2 Knick: polierter Kalkstein, Sternwarte der Priester
@modell('PyrKnick', 'Knickpyramide der Sterndeuter', G, stufen=2, ao=0.35, misch=.4, note='Steil geböschter Unterbau, flache Spitze, weiße Verkleidung mit herausgebrochenen Stellen, Goldband am Knick; ein Ring aus Sternen kreist um die Spitze')
def pyr_knick(a):
    if not fern(): a.ausmisten = alles_behalten
    F = ['#fbf4e4', '#f6ecd6', '#fffaf0', '#f0e4ca']; K = ['#c89a62', '#b98a54', '#d4a870']; sl1, y1 = (12. - 8.7) / 7.2, 7.2; w2, h2 = .95, 6.6
    def scha(seed, wmax, hh, sl, unten):
        g = rng(seed); L = [(g.uniform(-.8, .8) * wmax, (0.05 if unten else 1.0) * hh * g.uniform(.2, 1), g.uniform(.9, 2.2), g.uniform(.6, 1.3)) for _ in range(3)] + [(s * wmax * .96, hh * g.uniform(.1, .7), 1.1, 1.8) for s in (-1, 1)]
        def f(x, y):
            if not nah(): return None
            for cx, cy, rx, ry in L:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1: return (-.16, K[int(abs(x * 7 + y * 3)) % 3])
        return f
    for f in range(4):
        a += boesch(12., 8.7, y1, 9, 1.9, 1400 + f, TOR if f == 0 else 0, TH, farben=F, f=.03, vor=.02, schaden=scha(1410 + f, 10, y1, sl1, True)).r(0, f * 90, 0); a += boesch(8.7, w2, h2, 9, 1.7, 1420 + f, farben=F, f=.03, vor=.02, schaden=scha(1430 + f, 5, h2, 1.17, False)).t(0, y1, 0).r(0, f * 90, 0)
        # Goldband mit Schrift am Knick, Horusaugen darunter
        b = 17.4; m = (inschrift(b, .60, 1440 + f, 18, '#fff4dc', LAPIS, .03) if S.art == 'voll' and f == 0 else fries(b, .60, 'gold')); m = m + (sum((zier(b, .10, .12, GOLD).t(0, s * .36, 0) for s in (-1, 1)), M()) if nah() else M()); a += auf_boeschung(m, 12., sl1, y1 - .42, .05).r(0, f * 90, 0)
        for s in (-1, 1) if f else (-1, 1):
            z = zeichen('auge' if f % 2 == 0 else 'sonne' if S.art == 'q' else 'skarab', 1.9, .10, GOLD if f % 2 == 0 else LAPIS, *(('metall', 1.) if f % 2 == 0 else ('email', .35)), f=.03 if nah() else 0); lo, hi = z.box(); z = z.t(-(lo[0] + hi[0]) / 2, -.9, 0); a += auf_boeschung(z if s < 0 else z.sx(), 12., sl1, 4.6, .03, s * 5.6).r(0, f * 90, 0) if nah() else M()
        if nah(): a += rohr([(12.0, 0, 12.0), (8.7, y1, 8.7)], .10, seg(8, 5, 3), 'stein', '#fffaf0', zu=False, band=False).r(0, f * 90, 0) + rohr([(8.7, y1, 8.7), (w2, y1 + h2, w2)], .10, seg(8, 5, 3), 'stein', '#fffaf0', zu=False, band=False).r(0, f * 90, 0)
    # Rauer Kern unter den Bruchstellen ist die versetzte Lage selbst; am Fuß liegen die abgestürzten Platten
    if S.art in ('voll', 'pc'):
        g = rng(1450)
        for i in range(14): s = g.uniform(.25, .7); f = i % 4; a += brocken_(s, 1451 + i, F[i % 4] if i % 3 else K[i % 3], flach=.45).r(g.uniform(-14, 14), g.uniform(0, 90), g.uniform(-14, 14)).t(g.uniform(3.2, 11) * (1 if i % 2 else -1), s * .25, 12.4 + g.uniform(.1, .7)).r(0, f * 90, 0)
    yt = y1 + h2; sp = dreh([(w2 * 1.4142, 0), (0, .95)], 4 / max(S.q, 1e-6), 'metall', '#ffe08a', 1., hart=5, laengs=False).r(0, 45, 0).stoff('sonne'); a.teil(sp.t(0, yt, 0), (0, yt + .3, 0), pulst(.05, 3)); a += rundum(lambda i: block(2 * w2 + .24, .12, .16, 1470 + i, GOLD, .02, 0, 'metall', g=1., ohne='-z').t(0, yt, w2 + .04))
    # Sternenring um die Spitze
    r = 2.7; ri = rohr([(np.cos(t) * r, 0, np.sin(t) * r) for t in np.linspace(0, TAU, je(voll=72, pc=36, q=20, pcf=12, qf=10) + 1)[:-1]], .055, seg(8, 5, 3), 'metall', GOLD, 1., geschlossen=True)
    st = sum((stern_voll(.34 if k % 4 == 0 else .20).r(0, 90 - k * 22.5, 0).t(np.cos(k * TAU / 16) * r, 0, np.sin(k * TAU / 16) * r) for k in range(16 if nah() else 8)), M()); a.teil((ri + st.stoff('licht')).r(14, 0, 9).t(0, yt + .25, 0), (0, yt + .25, 0), Motion('starr', spin=1, axis=(-.15, 1, .24), bob=.12, bob_c=2))
    portal(a, 1480, 4.0, F, '#fbf4e4', '#f0e4ca', blatt=(LAPIS, '#ffffff', LAPIS, '#ffffff', GOLD, '#ffffff'), schrift=('#fff8e8', LAPIS)); a += gang2(1495, F, '#fbf4e4', decke=('email', '#1c2f7c', .3), boden='#f0e4ca')
    for s in (-1, 1): ob = als_netz(grund_obelisk); lo, hi = ob.box(); k = 5.2 / hi[1]; a += ob.s_(k).f('#fffaf0').t(s * 3.7, 0, 13.1)
    if nah(): a += sum((wehe(3.6, .8, .5, 1500 + s).t(s * 8.2, -.03, 12.2) + wehe(4.6, 1.0, .6, 1502 + s).r(0, 90, 0).t(s * 12.2, -.03, -s * 3.0) for s in (-1, 1)), M())
def grund_obelisk(k): TEM.obelisk(k)
def stern_voll(r, c='#fff0c0', n=5):
    """Stern mit gewölbten Seiten, von allen Seiten sichtbar."""
    p = np.array(stern2d(n, r, r * .42)); e = r * .20; V, F, N, k = [], [], [], 0
    for s in (1, -1):
        for i in range(len(p)): a_, b_ = p[i], p[(i + 1) % len(p)]; T = [(a_[0], a_[1], 0), (b_[0], b_[1], 0), (0, 0, s * e)]; T = T if s > 0 else [T[1], T[0], T[2]]; nn = np.cross(A(*T[1]) - T[0], A(*T[2]) - T[0]); V += T; N += [norm(nn[None])[0]] * 3; F.append((k, k + 1, k + 2)); k += 3
    m = M(np.array(V, float), np.array(N), None, np.repeat(lin(c)[None], k, 0), None, np.array(F)); m.U = uv('weiss', m.P[:, 0] * .1 + .5, 0 * m.P[:, 0] + .003, 0.); return m


# ================================================================ 3 Ziegel: steile rote Nubierpyramide mit Löwentor
@modell('PyrZiegel', 'Rote Ziegelpyramide der Löwin', G, stufen=2, ao=0.4, misch=.4, note='Steiler roter Ziegelbau mit türkis glasierten Kanten und Bändern, Zinnenkranz und großem Feuer; vor dem Eingang zwei Tortürme mit Löwenköpfen und Bannern')
def pyr_ziegel(a):
    if not fern(): a.ausmisten = alles_behalten
    F = ['#b8543a', '#c8644a', '#a8452e', '#d07858', '#b04c38', '#983c2a']; w0, w1, hh = 12., 4.3, 12.4; sl = (w0 - w1) / hh; G1 = '#25b0a6'
    for f in range(4):
        a += boesch(w0, w1, hh, 25, 1.15, 1600 + f, TOR if f == 0 else 0, TH, farben=F, f=.03, vor=.055).r(0, f * 90, 0)
        for y, b_, st, c in ((3.6, .62, 'borte', '#ffffff'), (6.8, .56, 'gold', '#ffffff'), (9.9, .50, 'borte', '#ffffff')):
            b = 2 * (w0 - y * sl) - .34; m = fries(b, b_, st, c=c, n=1) + (sum((zier(b, .11, .12, G1, 'email').t(0, s * (b_ / 2 + .04), 0) for s in (-1, 1)), M()) if nah() else M()); a += auf_boeschung(m, w0, sl, y, .07).r(0, f * 90, 0)
        a += rohr([(w0, 0, w0), (w1, hh, w1)], je(voll=.24, pc=.24, q=.22), seg(12, 7, 4), 'email', G1, .35, zu=False).r(0, f * 90, 0)
        # Löwenmedaillons zwischen den Bändern
        if nah() and f:
            for s in (-1, 1): a += auf_boeschung(medaillon(1.05, 1650 + f), w0, sl, 5.2, .06, s * 4.2).r(0, f * 90, 0)
        # Zinnen
        for k in range(5): zi = zinne(1.0, 1.05, .5, 1660 + f * 5 + k, F[k % 6], G1); a += zi.t((k - 2) * 1.72, hh + .30, w1 - .18).r(0, f * 90, 0) if nah() or k % 2 == 0 else M()
        a += (hohlkehle(2 * w1, .34, .16, farben=(G1, CREME_, KARNEOL, CREME_), rundstab=nah()).t(0, hh - .03, w1) if nah() else feld4((-w1, hh, w1), (w1, hh, w1), (w1, hh + .3, w1), (-w1, hh + .3, w1), 'email', G1, 1, 1)).r(0, f * 90, 0)
    a += deckel(0, 0) if False else absatz(w1 + .12, .01, hh + .30, 'mauer', '#c8785a')
    # Großes Feuer
    a += dreh(spline([(0, 0), (1.05, 0), (.92, .14), (.62, .42), (.88, .80), (1.45, 1.10), (1.55, 1.30), (1.42, 1.32), (1.20, 1.08), (0, .86)], je(voll=3, pc=2, q=1), (1, 6, 7)), seg(36, 16, 8), 'metall', GOLD, 1., laengs=False).t(0, hh + .30, 0); feuer(a, (0, hh + 1.22, 0), 1.12, 1.55, 1680, funken=2) if nah() else feuer(a, (0, hh + 1.22, 0), 1.12, 1.5, 1680)
    # Tortürme
    z1 = 13.6; D = 2.9; zm = z1 - D / 2 + .15
    for s in (-1, 1):
        x = s * 3.05
        for f in range(4): b0, b1 = (1.55, 1.30) if f % 2 == 0 else (D / 2, D / 2 - .25); t0 = (D / 2 if f % 2 == 0 else 1.55); m = boesch(b0, b1, 5.2, 12, .8, 1690 + f + 4 * s, farben=F, f=.025, vor=.03); m = m.kopie(); m.P[:, 2] += t0 - b0; a += m.r(0, f * 90, 0).t(x, 0, zm)
        a += kranz(2.6, D - .5, .5, .17, farben=(G1, CREME_, KARNEOL, CREME_, LAPIS, CREME_)).t(x, 5.2, zm); a += auf_boeschung(fries(2.4, .5, 'borte'), D / 2, .25 / 5.2, 1.0, .05).t(x, 0, zm) + (auf_boeschung(fries(2.2, .42, 'gold'), D / 2, .25 / 5.2, 4.75, .05).t(x, 0, zm) if nah() else M())
        a += GRAB.loewenkopf(1.45, (9000, 620, 220, 60, 40)).t(x, 2.72, zm + D / 2 - .42) if nah() else M(); a += (dreh([(.92, 0), (.98, .09), (.80, .12)], seg(40, 18, 10), 'metall', GOLD, 1., laengs=False).r(90, 0, 0).t(x, 3.42, zm + D / 2 - .20)) if nah() else M()
        if nah(): fahne(a, .9, 2.6, (s * 4.0, 5.0, zm + D / 2 + .20), KARNEOL if s < 0 else '#25b0a6', 'sonne', 1700 + s); fahne(a, .9, 2.6, (s * 2.1, 5.0, zm + D / 2 + .20), '#25b0a6' if s < 0 else KARNEOL, 'sonne', 1703 + s) if False else None
    a += quaderwand(TOR, 1.7, 5, .8, 1705, F, cm='#c0604a').t(0, TH, z1 - .3) + block(3.4, .36, .5, 1706, G1, .03, 0, 'email', g=.35).t(0, TH + .18, z1 - .15) + (kranz(3.1, 2.0, .42, .15, farben=(G1, CREME_, KARNEOL, CREME_)).t(0, TH + 1.7, z1 - 1.3)); fe, so, fl, fr = fluegelsonne(2.7, .7, .07); a += (fe + fl + fr + so).t(0, 3.55, z1 - .22)
    a += gang2(1710, F, '#c0604a', baender=((2.03, .34, 'borte', '#ffffff'), (.25, .24, 'gold', '#ffffff')), decke=('email', '#1c8f88', .3), boden='#c87858') + block(TOR + 2.0, .72, 1.0, 1715, '#d88a68', .02, 3, ohne='-y').t(0, -.25, z1 + .45)
    if nah(): a += sum((wehe(3.2, .8, .5, 1720 + s).t(s * 8.6, -.03, 12.2) + wehe(4.8, 1.1, .7, 1722 + s).r(0, 90, 0).t(s * 12.2, -.03, s * 2.0) for s in (-1, 1)), M())
def medaillon(r, seed): return dreh([(r, 0), (r * 1.08, .07), (r * .94, .11), (r * .90, .05), (0, .05)], seg(36, 18, 10), 'metall', GOLD, 1., laengs=False).r(90, 0, 0) + scheibe_(r * .90, .052, 'email', '#1c5f9c', .35).r(90, 0, 0) + GRAB.loewenkopf(r * 1.25, (6000, 380, 120, 40, 30)).t(0, -r * .62, -r * .18)
def zinne(b, h, d, seed, c, g1):
    """Dreistufige Zinne mit glasierter Kappe, steht auf y = 0."""
    return block(b, h * .45, d, seed, c, .02, 2, ohne='-y').t(0, h * .225, 0) + block(b * .62, h * .3, d * .96, seed + 1, c, .02, 1, ohne='-y').t(0, h * .60, 0) + block(b * .30, h * .25, d * .92, seed + 2, g1, .02, 0, 'email', ohne='-y', g=.35).t(0, h * .875, 0)


# ================================================================ 4 Obsidian: schwarzes Glas, die Spitze schwebt
def glasfeld(w0, w1, hh, nx, ny, seed=1, c=('#2a2146', '#3e3268', '#1d1732', '#33295a'), amp=.16, tor=0., torh=0.):
    """Geschliffene Glasfläche (Vorderseite +z): unregelmäßige Facetten, jede mit eigener Richtung."""
    r = rng(seed); nx = max(2, int(nx * je(voll=1.5, pc=1, q=.6, pcf=.35, qf=.3))); ny = max(1, int(ny * je(voll=1.5, pc=1, q=.6, pcf=.35, qf=.3))); sl = (w0 - w1) / hh; n0 = norm(A(0, sl, 1.)[None])[0]; X = np.zeros((nx + 1, ny + 1, 3))
    for i in range(nx + 1):
        for j in range(ny + 1):
            rand = i in (0, nx) or j in (0, ny); u = i / nx * 2 - 1 + (0 if rand else r.uniform(-.32, .32) * 2 / nx); y = hh * (j / ny + (0 if rand else r.uniform(-.30, .30) / ny)); w = w0 - sl * y; X[i, j] = A(u * w, y, w) + n0 * (0 if rand else r.uniform(-amp * .3, amp))
    V, N, U, C, F = [], [], [], [], []; q = 0; k = STREIFEN['email'][3]
    for i in range(nx):
        for j in range(ny):
            P = [X[i, j], X[i + 1, j], X[i + 1, j + 1], X[i, j + 1]]; T = [(0, 1, 2), (0, 2, 3)] if r.random() < .5 else [(0, 1, 3), (1, 2, 3)]
            for t in T:
                E = [P[z] for z in t]; m_ = np.mean(E, 0)
                if tor and min(e[1] for e in E) < torh + .1 and min(e[0] for e in E) < tor / 2 + .1 and max(e[0] for e in E) > -tor / 2 - .1: continue
                nn = norm(np.cross(E[1] - E[0], E[2] - E[0])[None])[0]; hell = lin(c[int(r.integers(len(c)))]) * (.8 + 1.5 * max(0, nn @ norm(A(.4, .8, .5)))); u0 = r.uniform(0, 9)
                for p in E: V.append(p); N.append(nn); U.append((u0 + p[0] * .02, (p[1] % 1) * k * .9)); C.append(hell)
                F.append((q, q + 1, q + 2)); q += 3
    if not V: return M()
    U = np.array(U); return M(np.array(V), np.array(N), uv('email', U[:, 0], U[:, 1], 0.), np.clip(np.array(C), 0, 1), np.full(len(V), .55), np.array(F))
def hinterwand(w0, w1, hh, tor=0., torh=0., d=-.12, st='email', c='#2a2144', g=.5):
    """Glatte Fläche hinter einer geböschten Seite, mit Öffnung für den Durchgang."""
    sl = (w0 - w1) / hh; n = norm(A(0, sl, 1.)[None])[0] * d; P = lambda x, y: tuple(A(x, y, w0 - y * sl) + n); w = lambda y: w0 - y * sl + d; Q = [(-w0 - d, w0 + d, 0, hh)] if not tor else None; b = je(voll=2, pc=3, q=4)
    if not tor: return feld4(P(-w(0), 0), P(w(0), 0), P(w(hh), hh), P(-w(hh), hh), st, c, b, 1, g)
    t = tor / 2; return feld4(P(-w(0), 0), P(-t, 0), P(-t, torh), P(-w(torh), torh), st, c, b, 1, g) + feld4(P(t, 0), P(w(0), 0), P(w(torh), torh), P(t, torh), st, c, b, 1, g) + feld4(P(-w(torh), torh), P(w(torh), torh), P(w(hh), hh), P(-w(hh), hh), st, c, b, 1, g)
def glasdorn(r, h, n=6, seed=1, c='#4a3a72', mat='atlas', spitz=.30, unten=.12):
    """Kantiger Glasdorn, steht mit etwas Überstand unter y = 0; harte Flächen, schiefe Spitze."""
    z = rng(seed); a = z.uniform(0, 1) + np.arange(n) * TAU / n + z.uniform(-.15, .15, n); rr = r * z.uniform(.82, 1.12, n); ob = h * (1 - spitz) + z.uniform(-.08, .08, n) * h; B = np.c_[np.cos(a) * rr, np.full(n, -unten * h), np.sin(a) * rr]; O = np.c_[np.cos(a) * rr * .80, ob, np.sin(a) * rr * .80]; sp = A(z.uniform(-.3, .3) * r, h, z.uniform(-.3, .3) * r); T, C = [], []
    for i in range(n):
        j = (i + 1) % n
        for t in ((B[i], O[j], B[j]), (B[i], O[i], O[j]), (O[i], sp, O[j])): T.append(t)
    P = np.array(T).reshape(-1, 3); F = np.arange(len(P)).reshape(-1, 3); fn = norm(np.cross(P[1::3] - P[0::3], P[2::3] - P[0::3])); N = np.repeat(fn, 3, 0); hell = .72 + .75 * np.clip(N @ norm(A(.4, .7, .6)), 0, 1) + .25 * P[:, 1] / h
    m = M(P, N, None, np.clip(lin(c) * hell[:, None], 0, 1), np.full(len(P), .5 if mat == 'atlas' else 0.), F); m.U = uv('email' if mat == 'atlas' else 'weiss', P[:, 0] * .05 + .5, (P[:, 1] % 1) * STREIFEN['email'][3] * .5 if mat == 'atlas' else 0 * P[:, 0] + .004, 0.); return m.stoff(mat)
def leiterbahn(P, r=.05, c='#c08cff', mat='lila'): return rohr(P, r, seg(6, 4, 3), 'weiss', c, zu=True).stoff(mat)


@modell('PyrObsidian', 'Obsidianpyramide der Nacht', G, stufen=2, ao=0.35, misch=.5, note='Geschliffenes schwarzes Glas mit violett glühenden Rinnen; das obere Drittel schwebt über einem Lichtkern, Splitter kreisen darum')
def pyr_obsidian(a):
    if not fern(): a.ausmisten = alles_behalten
    w0, w1, hh = 12., 4.85, 8.9; sl = (w0 - w1) / hh; L1 = '#b07cff'
    for f in range(4):
        a += (glasfeld(w0, w1, hh, 9, 6, 1800 + f, tor=TOR if f == 0 else 0, torh=TH) + (hinterwand(w0, w1, hh, TOR, TH) if f == 0 else M())).r(0, f * 90, 0); a += rohr([(w0, 0, w0), (w1, hh, w1)], je(voll=.22, pc=.22, q=.20), seg(4, 4, 4), 'email', '#2a2148', .5, zu=False).r(0, f * 90, 0)
        # Glührinnen: waagerechte Linien, Abzweige, Zeichenkreise
        if nah():
            g = rng(1810 + f)
            for y in (4.2, 7.0): b = (w0 - y * sl) - .5; a += auf_boeschung(leiterbahn([(-b, 0, 0), (b, 0, 0)], .055), w0, sl, y, .12).r(0, f * 90, 0)
            for k in range(je(voll=8, pc=6, q=4)):
                x = (k + .5 - je(voll=4, pc=3, q=2)) * 13. / je(voll=8, pc=6, q=4) + g.uniform(-.4, .4); y0 = 4.2; d = g.uniform(.5, 1.0) * (1 if k % 2 else -1); p = lambda x_, y_: A(x_, y_, w0 - y_ * sl) + norm(A(0, sl, 1)[None])[0] * .12; x = np.clip(x, -5.6, 5.6)
                a += leiterbahn([p(x, 4.2), p(x, 5.0), p(x + d * .6, 5.6), p(x + d * .6, 7.0)], .035).r(0, f * 90, 0)
                if abs(x) > 2.8 or f: a += leiterbahn([p(x * 1.2, 4.2), p(x * 1.2, 3.1), p(x * 1.2 + d * .5, 2.6), p(x * 1.2 + d * .5, 1.5)], .035).r(0, f * 90, 0) + leiterbahn([p(x * 1.2 + d * .5 + np.cos(t) * .2, 1.3 + np.sin(t) * .2) for t in np.linspace(0, TAU, 9)], .03).r(0, f * 90, 0)
            a += auf_boeschung(zeichen('auge', 1.5, .05, L1, 'weiss', .2, 0).stoff('lila').t(0, -.65, 0), w0, sl, 5.7, .16).r(0, f * 90, 0)
        a += (rohr([(-w1, hh, w1), (w1, hh, w1)], .09, seg(6, 4, 3), 'metall', '#caa0ff', 1.)).r(0, f * 90, 0) if nah() else M()
    a += absatz(w1, .01, hh, 'email', '#3a2e5e', 3.)
    # Lichtkern und schwebende Spitze
    a.teil(kristall(1.0, 2.7, 6, 'lila', '#c9a0ff', oben=.45, schlank=.9, unten=.5).t(0, hh + .25, 0) if nah() else kristall(1.0, 2.6, 4, 'lila', '#c9a0ff').t(0, hh + .2, 0), (0, hh + 1.2, 0), Motion('starr', spin=1, axis=(0, 1, 0), smin=.94, smax=1.06, sy=1, s_c=3))
    w2 = 3.75; h2 = 4.55; y2 = hh + 1.6; sp = M()
    for f in range(4): sp = sp + glasfeld(w2, .02, h2, 5, 4, 1840 + f, amp=.10).r(0, f * 90, 0) + (auf_boeschung(leiterbahn([(-w2 + .9, 0, 0), (w2 - .9, 0, 0)], .045), w2, w2 / h2, .8, .09) + auf_boeschung(leiterbahn([(-1.6, 0, 0), (0, 1.9, 0), (1.6, 0, 0)], .04), w2, w2 / h2, 1.1, .10) if nah() else M()).r(0, f * 90, 0)
    sp = sp + feld4((w2, 0, -w2), (-w2, 0, -w2), (-w2, 0, w2), (w2, 0, w2), 'email', '#33285a', 4., 1, .4).r(0, 0, 0); n_ = sp.N[-4:].mean(0); sp = sp + (sum((leiterbahn([(np.cos(t) * q, -.04, np.sin(t) * q) for t in np.linspace(0, TAU, 5) + np.pi / 4], .05) for q in (1.6, 3.2, 4.5)), M()) if nah() else M())
    a.teil(sp.t(0, y2, 0), (0, y2, 0), Motion('starr', osc=5, osc_c=1, axis=(0, 1, 0), bob=.22, bob_c=2)); g = rng(1860)
    for k in range(je(voll=3, pc=3, q=2, pcf=0, qf=0)):   # Splitterkränze
        m = M(); n = je(voll=12, pc=9, q=5)
        for i in range(n): w = i * TAU / n + g.uniform(-.2, .2); q = 4.4 + .8 * k + g.uniform(-.3, .3); m = m + (kristall(g.uniform(.10, .24), g.uniform(.4, .9), 5, 'atlas', '#54428a', schlank=.7) if i % 3 else kristall(.09, .42, 5, 'lila', L1)).r(g.uniform(-40, 40), g.uniform(0, 360), g.uniform(-40, 40)).t(np.cos(w) * q, hh + .3 + 1.1 * k + g.uniform(-.3, .3), np.sin(w) * q)
        a.teil(m, (0, hh + 1, 0), Motion('starr', spin=(1, -1, 1)[k], axis=(0, 1, 0), bob=.15, bob_c=2 + k, ph=k / 3))
    # Tor: zwei gebrochene Glaspfeiler und ein Sturz
    z1 = 13.6
    for s in (-1, 1):
        x = s * (TOR / 2 + .62); a += obsidianpfeiler(1.2, 4.9, 1.5, 1870 + s).t(x, 0, z1 - .75) + obsidianpfeiler(.8, 2.9, .9, 1873 + s).r(0, 20 * s, 0).t(s * 3.4, 0, z1 - .5); a += block(.30, TH + .3, 1.9, 1876 + s, '#3a2e5e', .02, 0, 'email', g=.5, ohne='-y').t(s * (TOR / 2 + .16), TH / 2 + .15, z1 - 1.5)
        if nah(): a += leiterbahn([(s * (TOR / 2 + .03), .1, z1 - .02), (s * (TOR / 2 + .03), TH + .05, z1 - .02)], .045) + zeichen('was' if s < 0 else 'ankh', 1.5, .04, L1, 'weiss', .2, 0).stoff('lila').t(x, 1.4, z1 + .03)
    a += block(TOR + 1.4, .8, 1.5, 1880, '#46387a', .05, 5, 'email', g=.5).t(0, TH + .42, z1 - .72) + (leiterbahn([(-TOR / 2, TH + .06, z1 + .06), (TOR / 2, TH + .06, z1 + .06)], .045) + zeichen('auge', .55, .04, L1, 'weiss', .2, 0).stoff('lila').t(0, TH + .15, z1 + .04) if nah() else M())
    a += block(TOR + 1.4, .5, 2.9, 1883, '#33295a', .03, 0, 'email', g=.5, ohne='-y').t(0, TH + .27, z1 - 2.5) + sum((block(.5, TH + .5, 2.6, 1884, '#33295a', .02, 0, 'email', g=.5, ohne='-y').t(s * (TOR / 2 + .28), TH / 2 + .25, z1 - 2.5) for s in (-1, 1)), M()); a += gang2(1885, ('#54428a', '#46387a'), '#6a56a0', baender=((2.03, .34, 'gold', '#c8a8ff'),), decke=('email', '#2a2050', .5), boden='#6a5690') + block(TOR + 1.8, .72, 1.0, 1890, '#5a4884', .02, 3, ohne='-y').t(0, -.25, z1 + .45)
    for i in range(je(voll=16, pc=12, q=7, pcf=0, qf=0)):   # Glasdornen am Fuß
        f = i % 4; x = g.uniform(3.6, 10.8) * (1 if (i // 4) % 2 else -1); s = g.uniform(.5, 1.3); a += (druse_(s, 1900 + i)).t(x, -.05, 12.1 + g.uniform(0, .5)).r(0, f * 90, 0)
    if nah(): a += sum((wehe(3.0, .8, .4, 1930 + s).t(s * 9.4, -.03, 12.3) + wehe(4.4, 1.0, .5, 1932 + s).r(0, 90, 0).t(s * 12.3, -.03, s * 4.0) for s in (-1, 1)), M())
def obsidianpfeiler(b, h, d, seed): return glasdorn(b * .62, h, 6, seed, '#3a2f60', spitz=.16, unten=.02).s_(1, 1, d / b)
def druse_(s, seed):
    r = rng(seed); m = M()
    for i in range(je(voll=7, pc=5, q=3)):
        w = r.uniform(0, TAU); k = s * r.uniform(.5, 1) * (1.5 if i == 0 else 1); c = glasdorn(k * .20, k * 1.15, 6 if S.art != 'q' else 5, seed * 9 + i, '#b890ff' if i == 2 else ['#3e3268', '#2a2146', '#50408a'][i % 3], 'lila' if i == 2 else 'atlas'); m = m + (c.r(np.cos(w) * 26, 0, np.sin(w) * 26).t(-np.sin(w) * k * .2, 0, np.cos(w) * k * .2) if i else c)
    return m


# ================================================================ 5 Schief: im Sand versunken, geborsten, von Forschern abgestützt
def aus_halle(m, w=HI + .22, r1=6.55, y1=6.5):
    """Dünen von außen: Punkte, die in der Halle lägen, rücken bis hinter ihre Wand oder über ihre Decke hinaus."""
    P = m.P; w_ = np.where(P[:, 1] < WH, w, w - (P[:, 1] - WH) * (w - r1) / (y1 - WH)); r = np.maximum(np.abs(P[:, 0]), np.abs(P[:, 2])); d = r < w_; q = np.abs(P[:, 0]) >= np.abs(P[:, 2])
    P[:, 0] = np.where(d & q, np.sign(P[:, 0]) * w_, P[:, 0]); P[:, 2] = np.where(d & ~q, np.sign(P[:, 2]) * w_, P[:, 2]); return m


@modell('PyrSchief', 'Versunkene schiefe Pyramide', G, stufen=2, ao=0.45, misch=.4, note='Um sechs Grad gekippt, Lagen herausgebrochen, die Spitze abgerutscht; hohe Dünen am Hang, Holzgerüst, Seilzug und Laternen der Ausgräber')
def pyr_schief(a):
    if not fern(): a.ausmisten = alles_behalten
    F = ['#d8a468', '#c89050', '#e2b478', '#b87c44', '#cc9a60']; K = '#8a5a3a'; w0, w1, hh = 14.1, 2.6, 14.0; sl = (w0 - w1) / hh; neig = (1.5, 0, 4.5); sink = -1.60; kipp = lambda m: m.t(0, 0, 0).r(*neig).t(0, sink, 0)
    def scha(f):
        g = rng(2010 + f); L = [(g.uniform(-9, 9), g.uniform(2, 11), g.uniform(.8, 2.4), g.uniform(.6, 1.2)) for _ in range(6)]
        def fn(x, y):
            if not nah(): return None
            if S.art != 'q' and y > hh - 1.1 and np.sin(x * 3.1 + f) > .1: return 'weg'
            if abs(x) > (w0 - y * sl) - 1.5 and np.sin(y * 2.3 + f * 2 + np.sign(x)) > .35: return (-.30, K)
            for cx, cy, rx, ry in L:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1: return (-.26, K)
        return fn
    for f in range(4):
        # vorn bleibt der Durchgang frei: die Öffnung ist so breit, dass auch die gekippte Wand nirgends in den Gang ragt
        a += kipp(boesch(w0, w1, hh, 20, 1.6, 2000 + f, TOR + 1.7 if f == 0 else 0, 4.9, farben=F, f=.07, vor=.13, schaden=scha(f)).r(0, f * 90, 0)); b = 2 * (w0 - 8.2 * sl) - 1.2; a += kipp(auf_boeschung(fries(b, .7, 'hiero', c='#e6bc84'), w0, sl, 8.05, .16).r(0, f * 90, 0))
    for f in range(4): a += kipp(hinterwand(w0, w1 + .55 * sl, hh - .55, TOR + 1.7 if f == 0 else 0, 4.9, -.40, 'schicht', '#7a5034', 0.).r(0, f * 90, 0))
    a += kipp(absatz(w1 + .55 * sl - .06, .01, hh - .55, 'schicht', '#a87850'))
    g = rng(2030)
    if nah():   # Bruchkrone und abgestürzte Quader
        for i in range(je(voll=16, pc=11, q=6)): w = i * 2.4; s = g.uniform(.35, .8); a += kipp(brocken_(s, 2031 + i, F[i % 5]).r(g.uniform(-25, 25), g.uniform(0, 90), g.uniform(-25, 25)).t(np.cos(w) * g.uniform(.3, 2.2), hh - .3 + s * .3, np.sin(w) * g.uniform(.3, 2.2)))
        for i in range(je(voll=22, pc=14, q=7)): s = g.uniform(.3, .85); f = [1, 2, 3, 0][i % 4]; x = g.uniform(3.6, 11) * (1 if i % 2 else -1); a += brocken_(s, 2060 + i, F[i % 5]).r(g.uniform(-20, 20), g.uniform(0, 90), g.uniform(-20, 20)).t(x, s * .25, 12.7 + g.uniform(0, .5)).r(0, f * 90, 0)
    # Abgerutschte goldene Spitze lehnt hinten am Hang
    sp = dreh([(1.75, 0), (0, 2.1)], 4 / max(S.q, 1e-6), 'metall', '#d8a43c', .9, hart=5, laengs=False).r(0, 45, 0) + (rundum(lambda i: auf_boeschung(zeichen('auge', .55, .03, LAPIS, 'email', .35, 0).t(0, -.2, 0), 1.24, 1.24 / 2.1, .75, .02)) if nah() else M()); a += sp.r(0, 25, 0).r(-38, 0, 24).t(-8.6, .35, -12.3)
    if nah(): a += brocken_(1.5, 2085, F[1]).r(12, 38, 40).t(-8.75, 3.95, 8.75)   # verrutschter Eckstein über der Hallenecke
    # Dünen am Hang
    for lx, lz, h, x, z, dr, sd in ((9.5, 5.0, 5.2, -11.2, -2.0, 90, 1), (7.5, 3.6, 3.2, -6.0, -12.2, 180, 2), (6.0, 2.6, 1.9, 8.2, 12.0, 0, 3), (7.0, 3.0, 2.3, 12.2, -5.0, -90, 4), (4.0, 2.2, 1.6, -7.8, 12.0, 0, 5)): a += aus_halle(wehe(lx, lz, h, 2090 + sd, grat=.05, nu=je(voll=56, pc=20, q=11, pcf=7, qf=5), nv=je(voll=34, pc=12, q=8, pcf=5, qf=4)).r(0, dr, 0).t(x, -.06, z))
    # Eingang: grob eingefasst, von Balken gestützt
    z1 = 13.6; H_ = '#a8763e'; bk = lambda p, q, b=.24, c=H_: LAG.brett(p, q, b, b, c)
    for s in (-1, 1):
        a += quaderwand(1.3, 3.6, 5, .8, 2100 + s, F, cm=ST).t(s * 2.15, 0, z1) + quaderwand(3.9, 3.6, 5, 1., 2103 + s, F, cm=OCKER, grob=True).r(0, s * 90, 0).t(s * 2.8, 0, z1 - 1.95); a += bk((s * 1.36, 0, z1 + .16), (s * 1.36, TH + .1, z1 + .16)) + (bk((s * 1.36, 1.7, z1 + .16), (s * .75, TH + .02, z1 + .16), .16) if nah() else M())
        a += saeule(3.9, .42, 2110 + s, 'papyrus', abb=None if s < 0 else 2.7).r(0, 0, s * -5 if s > 0 else 4).t(s * 3.75, -.35, z1 + .1)
    a += bk((-1.9, TH + .2, z1 + .16), (1.9, TH + .2, z1 + .16), .26) + quaderwand(TOR + .2, 1.1, 2, .9, 2115, F, cm=ST).t(0, TH, z1) + block(5.9, .5, 4.1, 2116, OCKER, .06, 8, ohne='-y').r(0, 0, 1.4).t(0, 3.75, z1 - 1.85) + inschrift(2.8, .5, 2117, 6, HELLS, LAPIS, .02).t(0, 3.02, z1 + .06)
    a += gang2(2120, F, ST, baender=((2.03, .34, 'hiero', '#d8a872'),), decke=('schicht', '#b08050', 0.), boden=OCKER)
    if nah():   # Gerüst rechts mit Seilzug, Laternen, Kisten
        x0, z0 = 6.4, 12.95; Hh = 6.2
        for x in (0, 2.6):
            for z in (0, 1.3): a += rohr([(x0 + x, 0, z0 + z), (x0 + x * .96, Hh, z0 + z)], .075, seg(8, 5, 4), 'eiche', '#b98a54')
        for y in (2.0, 4.0, 5.9): a += sum((rohr([(x0 - .3, y, z0 + z), (x0 + 2.9, y, z0 + z)], .05, seg(7, 4, 3), 'eiche', '#c89a62') for z in (0, 1.3)), M()) + sum((rohr([(x0 + x, y, z0 - .2), (x0 + x, y, z0 + 1.5)], .05, seg(7, 4, 3), 'eiche', '#c89a62') for x in (0, 2.6)), M())
        for y in (2.05, 4.05): a += sum((LAG.brett((x0 - .2, y + .05, z0 + .2 + i * .3), (x0 + 2.8, y + .05, z0 + .2 + i * .3), .26, .05, ['#a8763e', '#b98a54'][i % 2], n=(0, 1, 0)) for i in range(4)), M())
        a += rohr([(x0 + 2.6, 2.0, z0 + 1.35), (x0, 4.0, z0 + 1.35)], .04, seg(6, 4, 3), 'eiche', '#b98a54') + sum((LAG.brett((x0 + .3 + s_, .05, z0 + 1.6), (x0 + .3 + s_, 2.3, z0 + 1.34), .07, .05, '#b98a54') for s_ in (0, .5)), M()) + sum((LAG.brett((x0 + .3, y, z0 + 1.62 - y * .115), (x0 + .8, y, z0 + 1.62 - y * .115), .05, .05, '#c89a62') for y in np.arange(.35, 2.2, .35)), M())
        a += rohr([(x0 + 1.3, Hh - .2, z0 + .2), (x0 + 1.3, Hh + .3, z0 + 2.3)], .07, seg(8, 5, 4), 'eiche', '#a8763e') + dreh([(.16, -.05), (.12, 0), (.16, .05)], seg(16, 8, 6), 'eiche', '#8a5a30', laengs=False).r(0, 0, 90).t(x0 + 1.3, Hh + .12, z0 + 2.15)
        la = rohr([(0, 0, 0), (0, -3.1, 0)], .02, seg(5, 4, 3), 'seil', KORDEL) + block(.95, .5, .6, 2140, '#e2b478', .03, 3).t(0, -3.4, 0) + sum((rohr([(0, -3.0, 0), (s * .45, -3.15, .0), (s * .48, -3.65, 0)], .016, 4, 'seil', KORDEL) for s in (-1, 1)), M()); a.teil(la.t(x0 + 1.3, Hh, z0 + 2.15), (x0 + 1.3, Hh, z0 + 2.15), pendelt(4, 3, (0, 0, 1)))
        for x, y, z, k in ((x0 + 2.75, 3.85, z0 + 1.45, 0), (-1.36, TH - .05, z1 + .45, 1)): lt = LAG.haengelampe(.42); a.teil(lt.t(x, y, z), (x, y, z), pendelt(6, 3, (0, 0, 1), ph=.4 * k))
        a += LAG.kiste(.8, .55, .6, 2150).t(5.3, 0, 13.5) if False else M()
    for k in range(je(voll=3, pc=2, q=1, pcf=0, qf=0)): x, z = [(-5.0, 11.2), (4.5, 11.6), (11.5, 4.0)][k]; NAT.wehpartikel(a, [(x, 1.2, z + 1.0), (x + .8, 1.0, z + 1.0)], 2160 + k)


# ================================================================ 6 Garten: Terrassen voller Pflanzen, Wasserfälle
@modell('PyrGarten', 'Hängende Gärten', G, stufen=2, ao=0.4, misch=.3, note='Vier bepflanzte Terrassen mit Palmen, Blumen und Ranken; zwei Wasserfälle stürzen neben dem Portal in Becken, oben ein Goldpavillon')
def pyr_garten(a):
    if not fern(): a.ausmisten = alles_behalten
    W = [12., 9.7, 7.4, 5.1]; HH = [3.3, 2.9, 2.75, 2.6]; F = ['#e8d0a4', '#f0dcb4', '#dcc090', '#e4c89a']; GR = ['#2c6a2c', '#4a9a34', '#8cc848']; y = 0.; g = rng(2200); Y = []
    for i, (w, hh) in enumerate(zip(W, HH)):
        w1 = w - .30; wi = W[i + 1] if i < 3 else 0; Y.append(y + hh)
        a += rundum(lambda f: boesch(w, w1, hh, 5 if i == 0 else 4, 1.5, 2210 + i * 7 + f, TOR if i == 0 and f == 0 else 0, TH, farben=F, f=.04, vor=.05).t(0, y, 0))
        for f in range(4):
            if nah():   # gemalte Bogennischen mit Türkisgrund zwischen Pilastern
                n = [6, 5, 4, 3][i]
                for k in range(n):
                    x = (k + .5 - n / 2) * 2 * (w - .8) / n
                    if f == 0 and (i == 0 and abs(x) < 6.4 or abs(abs(x) - 4.3) < 1.7): continue
                    b = .72; h_ = hh * .34; bo = np.array([(-b, -h_), (b, -h_), (b, h_ * .45)] + [(np.cos(t) * b, h_ * .45 + np.sin(t) * b * .8) for t in np.linspace(.35, np.pi - .35, je(voll=9, pc=4, q=3))] + [(-b, h_ * .45)]); ni = lochplatte(bo, [], .0, 'email', ['#2aa79a', '#2c6fc0'][(k + i) % 2], g=.3)
                    if S.art in ('voll', 'pc'): ni = ni + rohr([(p[0], p[1], .02) for p in np.vstack([bo, bo[:1]])], .05, seg(8, 4, 3), 'metall', GOLD, 1.) + zeichen(['ankh', 'feder', 'schilf2', 'auge'][(k + f) % 4], h_ * 1.1, .02, GOLD, f=0).t(0, -h_ * .75, .01)
                    a += auf_boeschung(ni, w, .30 / hh, y + hh * .47, .05, x).r(0, f * 90, 0)
            # Pflanztrog: Brüstung vorn, Erde dahinter
            m = block(2 * w1 + .1, .46, .26, 2230 + i * 4 + f, HELLS, .025, 5, ohne='-y', fein=.4, bahn=je(voll=.4, pc=.8)).t(0, y + hh + .20, w1 - .10) if nah() else feld4((-w1, y + hh, w1), (w1, y + hh, w1), (w1, y + hh + .4, w1), (-w1, y + hh + .4, w1), 'stein', HELLS, 1, 1); a += m.r(0, f * 90, 0) + (fries(2 * w1, .26, 'borte').t(0, y + hh + .20, w1 + .036).r(0, f * 90, 0) if nah() else M())
        a += absatz(w1 - .1, max(wi - .02, .01), y + hh + (.26 if i < 3 else .02), 'sand', '#6a4a30' if i < 3 else HELLS); y += hh
    # Rasen, Büsche, Blumen, Ranken: je Terrassenseite eine Gruppe, die um die Brüstung schwingt
    BL = [('#f4b8d0', '#fff0f6'), ('#ff8a30', '#ffd070'), ('#b070ff', '#e8d0ff'), ('#ffffff', '#fff4c0')]
    for i in range(4):
        w1 = W[i] - .30; wi = W[i + 1] if i < 3 else 2.9; yy = Y[i] + (.26 if i < 3 else .24); m_ = (w1 + wi) / 2 - .05
        for f in range(4):
            fr = lambda x: f == 0 and abs(abs(x) - 4.3) < 1.35; B = M()
            if not nah(): a += sum((kugel(.8, seg(8, 5, 4, 5, 4), 'blatt', GR[(k + f) % 3], sy=.75).t((k - 1.5) * w1 * .5, yy + .2, m_) for k in range(4) if not fr((k - 1.5) * w1 * .5)), M()).r(0, f * 90, 0); continue
            n = int(je(voll=90, pc=26, q=7) * w1 / 9); X = g.uniform(-w1 + .3, w1 - .3, n); X = X[[not fr(x) for x in X]]; P = np.c_[X, np.full(len(X), yy - .03), g.uniform(max(wi + .12, w1 - 1.5), w1 - .25, len(X))]; B = B + halme(P, _zuf(g, len(P)), g.uniform(.25, .5, len(P)), je(voll=.04, pc=.07, q=.16), GR, seed=2300 + i * 4 + f, seg=je(voll=4, pc=2, q=1))
            nb = int(round(je(voll=1.3, pc=.55, q=.20) * w1)); nb = max(3, nb)
            for k in range(nb):
                x = (k + .5 - nb / 2) * 2 * (w1 - .7) / nb + g.uniform(-.3, .3)
                if fr(x): continue
                p = A(x, yy, max(m_, w1 - .9) + g.uniform(-.2, .2)); s = g.uniform(.55, .85); art = (k + i + f) % 3; sd = 2320 + i * 40 + f * 10 + k
                if art == 0: b = busch(s, sd, [GR, ['#1f5a3a', '#3a8a4a', '#7cc060']][k % 2], ['#ff7aa8', '#ffd24a', '#ff5a4a', '#c98cff'][(k + f) % 4])
                elif art == 1: b = blumenbeet(s, sd, BL[(k + i) % 4])
                else: b = busch(s * 1.2, sd, ['#24602c', '#48902e', '#a0d050'])
                B = B + b.t(*p)
            nr = je(voll=8, pc=5, q=3)
            for k in range(nr):   # hängende Ranken über die Brüstung
                x = (k + .5 - nr / 2) * 2 * (w1 - .5) / nr + g.uniform(-.7, .7); L_ = g.uniform(1.0, 2.3)
                if fr(x) or f == 0 and i == 0 and abs(x) < 3.2: continue
                B = B + efeu([(x, Y[i] + .46, w1 + .02), (x + .05, Y[i] + .30, w1 + .16), (x + g.uniform(-.2, .2), Y[i] - L_ * .5, w1 + .22), (x + g.uniform(-.3, .3), Y[i] - L_, w1 + .30)], int(je(voll=60, pc=34, q=44) * L_), 2400 + i * 40 + f * 10 + k, je(voll=.20, pc=.26, q=.24), je(voll=.17, pc=.23, q=.21), ['#1e5a26', '#3c8a30', '#78b840', '#b4e060'], streu=.13, akzent='#ff8ac0' if k % 3 == 0 else None, akz=.18, stiele=S.art == 'voll')
            w = np.radians(f * 90); a.wiege(B.r(0, f * 90, 0), (np.sin(w) * w1, Y[i] + .4, np.cos(w) * w1), .9, 3, (np.cos(w), 0, -np.sin(w)), ph=(i * .31 + f * .23) % 1)
    KR = M()
    for x, z, i, s in ((-8.7, 8.7, 0, 1.05), (8.7, 8.7, 0, 1.15), (8.8, -8.6, 0, 1.0), (-8.7, -8.7, 0, 1.1), (-6.4, -6.3, 1, .9), (6.5, 6.3, 1, .85), (-4.0, 4.0, 3, .7), (4.0, -4.0, 3, .75)):   # Palmen auf den Ecken
        q = Sammler(); NAT.palme(q, [(0, -.05, 0), (.10, 1.2, .02), (.35, 2.6, -.02), (.75, 4.0, -.06)], 2500 + int(x * 3 + z), 2.5, je(voll=15, pc=9, q=6), .26, .16, 2, 1.0); dr = np.degrees(np.arctan2(x, z)) - 90; T = lambda m: m.s_(s).r(0, dr, 0).t(x, Y[i] + .2, z); a += T(q.fest)
        for m, p, gr, cy, ax, ph in q.w: a.wiege(T(m), tuple(T(M(np.array([p], float), np.array([[0, 1., 0]]), None, None, None, np.zeros((0, 3), int))).P[0]), gr, cy, ax, ph)
    # Pavillon
    yp = Y[3]; a += sum((saeule(1.9, .17, 2550 + k, 'lotus', stiele=6, c='#f4e6c4').t(sx * 1.7, yp, sz * 1.7) for k, (sx, sz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)))), M()) + block(4.1, .20, 4.1, 2555, HELLS, .03, 2).t(0, yp + 1.98, 0) if nah() else M()
    a += dreh([(2.95, 0), (2.55, .16), (1.2, .95), (.25, 1.35), (0, 1.75)], 4 / max(S.q, 1e-6), 'metall', '#f0c050', 1., hart=20, laengs=False).r(0, 45, 0).t(0, yp + (2.05 if nah() else 1.6), 0) + (M() if nah() else block(3.6, 1.7, 3.6, 1, HELLS, 0, 0, ohne='-y').t(0, yp + .8, 0)); a += dreh([(0, 0), (1.35, 0), (1.45, .10), (1.38, .50), (1.24, .50), (1.24, .34), (0, .34)], seg(28, 14, 8), 'stein', HELLS, laengs=False).t(0, yp, 0) if nah() else M()
    if nah(): a.teil(scheibe_(1.24, .40, 'weiss', '#5fd0e8', .5, mat='aqua').t(0, yp, 0), (0, yp + .4, 0), pulst(.01, 4)); q = A(0, yp + .4, 0); a += dreh(spline([(.05, 0), (.07, .5), (.20, .75), (.05, .80), (0, .8)], 2), seg(12, 7, 5), 'metall', GOLD, 1., laengs=False).t(*q); a.teil(lotus3(.42, 2560).t(0, yp + 1.2, 0), (0, yp + 1.2, 0), dreht(1))
    # Wasserfälle links und rechts des Portals, Terrasse für Terrasse
    for s in (-1, 1):
        x = s * 4.3
        for i in range(2, -1, -1):
            wz = W[i] - .30; a += rinne(2.0, wz - W[i + 1] + .42, 2570 + i).t(x, Y[i] + .10, (wz + W[i + 1]) / 2 + .10) if nah() else M(); wasserfall(a, (x, Y[i] + .44, wz + .24), 1.5, HH[i] + (.10 if i else .06) - (.0 if i else -.0), 2580 + i + 5 * s, aus=.18)
        # Quelle: Löwenmaul in der obersten Wand
        a += GRAB.loewenkopf(1.0, (6000, 420, 130, 40, 30)).t(x, Y[2] + .55, W[3] - .20) if nah() else M()
        bx = dreh(spline([(0, 0), (1.35, 0), (1.42, .12), (1.38, .46), (1.18, .48), (1.16, .30), (0, .28)], je(voll=2, pc=1, q=1), (1, 2, 3, 4)), seg(30, 14, 8), 'stein', HELLS, laengs=False).s_(1, 1, .72); a += bx.t(x, 0, 12.55); a.teil(scheibe_(1.18, .36, 'weiss', '#5fd0e8', .5, mat='aqua').s_(1, 1, .72).t(x, 0, 12.55), (x, .36, 12.55), pulst(.008, 5))
        if nah(): a.teil(lotus3(.26, 2590 + s).t(x + .7 * s, .40, 12.9), (x + .7 * s, .4, 12.9), Motion('starr', bob=.02, bob_c=4, osc=8, osc_c=2, axis=(0, 1, 0)))
    portal(a, 2600, 4.0, F, '#f0dcb4', '#e4c89a', blatt=('#2aa79a', CREME_, '#4a9a34', CREME_, '#ff8ac0', CREME_), schrift=(HELLS, '#2aa79a')); a += gang2(2615, F, '#f0dcb4', baender=((2.03, .34, 'borte', '#ffffff'), (.25, .24, 'borte', '#ffffff')), decke=('email', '#2aa79a', .3))
    if nah():
        for s in (-1, 1): a.wiege(efeu([(s * 2.5, 4.55, 13.5), (s * 2.52, 3.6, 13.72), (s * 2.35, 2.2, 13.72), (s * 2.45, .9, 13.74)], 150, 2620 + s, .20, .17, ['#1e5a26', '#3c8a30', '#78b840', '#b4e060'], streu=.16, akzent='#ff8ac0', akz=.2), (s * 2.5, 4.5, 13.6), .4, 2); a += wehe(3.6, .8, .45, 2630 + s).t(s * 9.2, -.03, 12.2)
class Sammler:
    """Fängt feste und wiegende Teile eines Modells auf."""
    def __init__(s): s.fest = M(); s.w = []; s.holz = []; s.clips = []
    def __iadd__(s, m): s.fest = s.fest + m; return s
    def wiege(s, m, pivot=(0, 0, 0), grad=1.5, cyc=3, axis=(0, 0, 1), ph=0.0): s.w.append((m, pivot, grad, cyc, axis, ph)); return s
    def teil(s, m, *a, **k): s.fest = s.fest + m; return s
    tuch = teil
def _zuf(g, n): w = g.uniform(0, TAU, n); return np.c_[np.cos(w), 0 * w, np.sin(w)]
def busch(s, seed, farben, akz=None):
    B = wolken(je(voll=5, pc=3, q=2), (0, s * .45, 0), (s * .52, s * .40, s * .52), s * je(voll=.36, pc=.42, q=.50), seed); return sum(krone(B, int(je(voll=420, pc=200, q=200) * s), .17 * je(voll=1, pc=1.15, q=1.3), .12 * je(voll=1, pc=1.2, q=1.4), farben, 'oval', seed, akzent=akz, akz=.14 if akz else 0., fein=je(voll=2, pc=0, q=0)), M())
def blumenbeet(s, seed, farben):
    g = rng(seed); n = je(voll=9, pc=4, q=3); m = M(); P = np.c_[g.uniform(-s * .5, s * .5, n), np.zeros(n), g.uniform(-s * .3, s * .3, n)]
    for i, p in enumerate(P): h = s * g.uniform(.6, 1.0); q = p + A(g.normal(0, .05), h, g.normal(0, .05)); m = m + stiel([p, (p + q) / 2 + A(.03, 0, 0), q], .012, .008) + bluete(q, norm(A(g.normal(0, .3), 1, .5 + g.normal(0, .3))[None])[0], .13 * je(voll=1, pc=1, q=1.4), je(voll=7, pc=5, q=5), farben, seed=seed + i, lagen=je(voll=2, pc=1), mitte='#f6c840' if S.art == 'voll' else None)
    return m + halme(np.c_[g.uniform(-s * .5, s * .5, n * 2), np.zeros(n * 2), g.uniform(-s * .3, s * .3, n * 2)], _zuf(g, n * 2), s * .55, .04, ['#2c6a2c', '#5aa83c', '#a4d860'], seed=seed + 40)
def lotus3(r, seed, farben=('#ff9ac8', '#ffe4f2')): return GRAB.lotosbluete(r, farben[0])
def rinne(b, l, seed):
    """Wasserrinne auf der Terrasse, Wasser glänzt; Mitte im Ursprung, fließt nach +z."""
    return sum((block(.22, .42, l, seed + s, HELLS, .02, 2, ohne='-y').t(s * (b / 2 - .11), .2, 0) for s in (-1, 1)), M()) + feld4((-b / 2 + .2, .32, l / 2), (b / 2 - .2, .32, l / 2), (b / 2 - .2, .32, -l / 2), (-b / 2 + .2, .32, -l / 2), 'weiss', '#7fdcf0', 9, 1, .5).stoff('aqua')
