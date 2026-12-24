"""Tempel: Obelisk, Säulen, Wände mit Reliefs, Tore, Pylon, Thron, Sonnenstein, Banner, Treppe, Stufenpyramide."""
from wueste import *
G = 'Pyramide und Tempel'


def rundstaebe(w, h, r, z, neig=0.0, c=HELLS):
    """Senkrechte Rundstäbe an beiden Kanten einer Wand."""
    return sum((rohr([(s * (w / 2 - h * neig * q), h * q, z - h * neig * q) for q in (0, 1)], r, seg(12, 6, 4), 'stein', c, zu=False) for s in (-1, 1)), M()) if nah() else M()


@modell('Obelisk', 'Obelisk', G, 'SG_Obelisk', stufen=2, ao=0.4, note='Schaft mit eingemeißelten Zeichen auf allen vier Seiten, glimmende Goldspitze')
def obelisk(a):
    a += block(2.10, 0.32, 2.00, 1, OCKER, 0.03, 6, ohne='-y').t(0, 0.16, 0) + block(1.72, 0.30, 1.66, 2, ST, 0.025, 5, ohne='-y').t(0, 0.47, 0); y0, y1, b0, b1 = 0.62, 8.10, 0.60, 0.40; L = y1 - y0
    for f in range(4):
        w = np.degrees(np.arctan2(b0 - b1, L)); H_ = np.hypot(L, b0 - b1); q = M()
        if nah(): n = 4; seg_ = [(i / n, (i + 1) / n) for i in range(n)]
        else: seg_ = [(0, 1)]
        for i, (t0, t1) in enumerate(seg_):
            ba, bb = b0 + (b1 - b0) * t0, b0 + (b1 - b0) * t1; bi = bb * 1.10; h_ = H_ * (t1 - t0); y = H_ * t0
            if nah(): q = q + inschrift(bi, h_, 40 + f * 7 + i, None, HELLS, LAPIS, 0.022, 0.13, 0.3, spalten=True).t(0, y + h_ / 2, 0) + sum((feld4(*(p if s > 0 else [p[1], p[0], p[3], p[2]]), 'stein', ST, 0.5, 1) for s in (-1, 1) for p in [[(s * bi / 2, y, 0), (s * ba, y, 0), (s * bb, y + h_, 0), (s * bi / 2, y + h_, 0)]]), M())
            else: q = q + feld4((-ba, y, 0), (ba, y, 0), (bb, y + h_, 0), (-bb, y + h_, 0), 'stein', ST, h_ * 0.6)
        a += q.r(-w, 0, 0).t(0, y0, b0).r(0, f * 90, 0)
        if S.art in ('voll', 'pc'): a += rohr([(b0, y0, b0), (b1, y1, b1)], 0.020, seg(8, 4, 3), 'stein', HELLS, zu=False).r(0, f * 90, 0)
        if nah(): a += fries(1.70, 0.16, 'gold').t(0, 0.47, 0.832).r(0, f * 90, 0)
    a += block(b1 * 2 + 0.05, 0.10, b1 * 2 + 0.05, 5, GOLD, 0.02, 0, 'metall', g=1.0, lf=True).t(0, y1 + 0.02, 0)
    sp = dreh([(0, 0.02), (b1 * 1.40, 0.02), (0, 0.86)], 4 / max(S.q, 1e-6), 'metall', '#ffd070', 1.0, hart=5, laengs=False).r(0, 45, 0).stoff('sonne'); a.teil(sp.t(0, y1 + 0.05, 0), (0, 8.4, 0), pulst(0.04, 3)); a += wehenring(1.05, 1.0, 0.45, 0.20, 3)


@modell('Saeule', 'Papyrussäule', G, 'SG_Saeule', stufen=2, ao=0.4, note='Bündelschaft, bemaltes Kelchkapitell, glimmender Stein')
def saeule_(a): a += saeule(5.75, 0.60, 1); a.teil(edelstein(0.085, '#ffb040', mat='sonne').t(0, 3.08, 0.635), (0, 3.08, 0.635), pulst(0.18, 3)); a += wehenkreis(0.80, 0.24, 0.13, 5)


@modell('SaeuleBruch', 'Umgestürzte Säule', G, 'SG_SaeuleBruch', stufen=2, ao=0.45, note='Stumpf mit Bruchfläche, liegende Trommeln mit Kapitell, rieselnder Sand')
def saeule_bruch(a):
    r = 0.60; s = saeule(5.75, r, 2, abb=1.95).kopie(); P = s.P; k = np.clip((P[:, 1] - 1.35) / 0.6, 0, 1); P[:, 1] -= k * (0.22 + 0.30 * rauschen(P * [1, 0, 1], 3.2, 7, 2) + 0.18 * P[:, 0]); s.N = normalen(P, s.F, s.N); a += s
    def bruch(R, seed, c=HELLS):   # raue Bruchfläche
        n = seg(28, 12, 7); m = dreh([(R * q, 0.0) for q in (1, .72, .4, 0)][::-1] if nah() else [(0, 0), (R, 0)], n, 'stein', c, laengs=False); m = m if m.N[:, 1].sum() > 0 else M(m.P, -m.N, m.U, m.C, m.G, m.F[:, ::-1]); m.P[:, 1] += 0.10 * rauschen(m.P, 5.0, seed, 3) * R * np.clip(1.3 - np.hypot(m.P[:, 0], m.P[:, 2]) / R, 0.2, 1); m.N = normalen(m.P, m.F, None); return m
    b = bruch(r * 0.96, 3); b.P[:, 1] += 1.95 - (0.22 + 0.30 * rauschen(b.P * [1, 0, 1], 3.2, 7, 2) + 0.18 * b.P[:, 0]); b.N = normalen(b.P, b.F, None); a += b
    x = 0.95
    for i, (l, w, ro) in enumerate(((1.05, 38, 0), (0.92, 31, 14))):   # liegende Trommeln
        mo = lambda th, y: 1 + 0.050 * np.abs(np.cos(th * 4)) ** 0.7 - 0.02; m = dreh([(r * 0.93, 0), (r * 0.97, 0.03), (r * 0.97, l - 0.03), (r * 0.93, l)], seg(64, 24, 8), 'stein', [ST, HELLS][i], mod=mo if S.art in ('voll', 'pc') else None); m = m + bruch(r * 0.95, 20 + i, OCKER).t(0, l, 0) + bruch(r * 0.95, 30 + i, OCKER).r(180, 0, 0)
        if nah() and i == 0: m = m + friesring(r * 0.99, l * 0.5, 0.42, 'gold', int(je(voll=48, pc=16, q=8)))
        a += m.r(0, ro, 0).r(90, 0, 0).r(0, w, 0).t(x, r * 0.93 - 0.05, 0.10 + i * 0.95)
    k = kapitell(r * 0.95, 1.0); a += k.r(72, 0, 0).r(0, 74, 0).t(2.18, 0.72, 1.55)
    for i, (px, pz, s_) in enumerate(((1.9, 0.5, .20), (0.4, 1.3, .16), (2.9, 1.0, .22), (1.2, 2.3, .14), (3.05, 2.3, .15))): a += brocken_(s_, 60 + i, ST).t(px, s_ * 0.45, pz) if nah() else M()
    a += wehe(1.9, 1.15, 0.30, 11).t(1.65, -0.03, 1.15); a += wehenkreis(0.80, 0.28, 0.18, 6)
    for i in range(3 if nah() else 0): a.teil(kristall(0.016, 0.05, 4, 'atlas', SANDH).t(0.1 * i - 0.1, 1.75, 0.58), (0.1 * i - 0.1, 1.75, 0.58), Motion('tropfen', bob=0.80, bob_c=8, smin=0.6, ph=i / 3))


def reliefwand(a, w, h, d, seed=1, kranz_=0.62, figuren=(('falke', 1), ('schakal', -1)), auf=0.05, sockel_=0.42, band=0.42, stein_c=OCKER, mitte=True, feld=0.95, fig=None, unten=False):
    """Tempelwand: Quaderkern, Rundstäbe, Kranzgesims, zwei Schriftbänder, Relieffiguren. Vorderseite bei z = d/2."""
    zf = d / 2; hw = h - kranz_; y1 = hw - 0.10; y0 = sockel_
    a += block(w, sockel_, d + 0.10, seed, ROT, 0.03, 5, ohne='-y').t(0, sockel_ / 2, 0)
    a += quaderwand(w - 0.06, y1 - y0 + 0.10, max(2, int(round((y1 - y0) / 0.48))), feld, seed + 1, [OCKER, '#d29858', '#deab70', '#cc8f52'], 0.12, 0.014, cm=stein_c).t(0, y0, zf)
    a += quaderwand(w - 0.06, y1 - y0 + 0.10, max(2, int(round((y1 - y0) / 0.48))), feld * 1.2, seed + 2, [OCKER, '#d29858', '#deab70'], 0.12, 0.014, cm=stein_c, fein=0.3, grob=True).r(0, 180, 0).t(0, y0, -zf)
    for s in (-1, 1): a += (quaderwand(d - 0.02, y1 - y0 + 0.10, max(2, int(round((y1 - y0) / 0.48))), 0.6, seed + 3, [OCKER, '#d29858'], 0.12, 0.014, cm=stein_c, fein=0.3, grob=True)).r(0, s * 90, 0).t(s * (w / 2 - 0.03), y0, 0)
    a += rundstaebe(w, hw, 0.055, zf + 0.02) + kranz(w, d, kranz_, 0.20).t(0, hw, 0)
    b = w - 0.36; a += inschrift(b, band, seed + 5, None, HELLS, LAPIS, 0.022).t(0, hw - 0.10 - band / 2, zf + 0.055) + inschrift(b, band, seed + 9, None, HELLS, '#a04028', 0.022).t(0, y0 + 0.10 + band / 2, zf + 0.055)
    if nah():
        for y in (hw - 0.10 - band / 2, y0 + 0.10 + band / 2): a += sum((zier(b, 0.045, 0.075, GOLD).t(0, y + s * (band / 2 + 0.018), zf + 0.035) for s in (-1, 1)), M()) + sum((block(0.05, band, 0.07, 3, HELLS, 0.008, 0).t(s * (b / 2 + 0.02), y, zf + 0.03) for s in (-1, 1)), M())
    return hw - 0.10 - band, y0 + 0.10 + band, zf + 0.045


@modell('Tempelwand', 'Tempelwand mit Reliefs', G, 'SG_Tempelwand', stufen=2, ao=0.4, misch=1.0, note='Horus und Anubis verehren die geflügelte Sonne; zwei Fackeln brennen')
def tempelwand(a):
    yo, yu, z = reliefwand(a, 7.9, 6.45, 1.20, 100); h = yo - yu
    a += tafel(7.0, h - 0.24, 'stein', HELLS, bahn=je(voll=0.5, pc=1.1, q=h)).t(0, yu + 0.12, z + 0.002) if nah() else M()
    for s, k, kr in ((-1, 'falke', 'weiss'), (1, 'schakal', None)): f = figur(k, h * 0.76, 0.10, kr); a += (f if s < 0 else f.sx()).t(s * 2.35, yu + 0.16, z)
    fe, so, fl, fr = fluegelsonne(3.5, 0.95, 0.09); a += (fe + fl + fr).t(0, yo - 0.62, z) + so.t(0, yo - 0.62, z); a += ankh(1.35, 0.13).t(0, yu + 0.42, z + 0.05)
    if nah(): a += sum((zeichen(n, 0.42, 0.03, [LAPIS, TUERKIS, KARNEOL][i % 3], 'email', 0.3).t(s * (3.30), yu + 0.35 + i * 0.52, z) for s in (-1, 1) for i, n in enumerate(('djed', 'auge', 'sonne', 'schilf2', 'kobra'))), M())
    for s in (-1, 1):
        x = s * 1.0; p = (x, 3.72, 0.98); a += dreh([(0, -0.30), (0.05, -0.28), (0.07, -0.12), (0.16, 0.0), (0.19, 0.10), (0.165, 0.10), (0.0, 0.04)], seg(16, 8, 5), 'metall', GOLD, 1.0, laengs=False).t(x, 3.62, 0.98) + rohr([(x, 3.40, 0.62), (x, 3.38, 0.86), (x, 3.42, 0.98)], 0.035, seg(8, 5, 3), 'metall', GOLD2, 1.0); feuer(a, p, 0.15, 0.62, 5 + s, funken=0)
    a += wehenring(3.98, 0.66, 0.42, 0.30, 12)


@modell('Wandrelief', 'Wandrelief mit Horusauge', G, 'SG_Wandrelief', stufen=2, ao=0.4, misch=1.0, note='Großes Udjat-Auge über der Flügelsonne, das Auge glimmt')
def wandrelief(a):
    yo, yu, z = reliefwand(a, 4.10, 3.40, 0.44, 140, 0.40, sockel_=0.22, band=0.27, feld=0.8); h = yo - yu; a += tafel(3.62, h - 0.12, 'stein', HELLS, bahn=je(voll=0.4, pc=0.8, q=h)).t(0, yu + 0.06, z + 0.002) if nah() else M()
    fe, so, fl, fr = fluegelsonne(2.10, 0.46, 0.05, schlangen=False); a += (fe + fl + fr + so).t(0, yu + 0.42, z); a += zeichen('auge', 1.0, 0.045, GOLD).t(0, yo - 1.10, z)
    a.teil(edelstein(0.088, '#ffc050', mat='sonne').t(-0.02, yo - 1.10 + 0.54, z + 0.045), (-0.02, yo - 0.56, z + 0.05), pulst(0.22, 2))
    for s, k in ((-1, 'mensch'), (1, 'katze')): f = figur(k, h * 0.74, 0.06, 'sonne' if s > 0 else 'federn'); a += (f if s < 0 else f.sx()).t(s * 1.36, yu + 0.10, z)
    a += wehenring(2.08, 0.27, 0.22, 0.16, 14)


@modell('Siegeltuer', 'Versiegelte Tür', G, 'SG_Siegeltuer', stufen=2, ao=0.4, note='Zwei Steinflügel mit Schnur und Lehmsiegel, das Siegel glimmt')
def siegeltuer(a):
    w, h = 4.10, 3.91; hk = 0.50; hw = h - hk
    for s in (-1, 1): a += block(0.78, hw, 1.06, 200 + s, ST, 0.03, 2, ohne='-y', kerbe=1.2).t(s * (w / 2 - 0.39), hw / 2, 0); a += inschrift(0.50, 2.50, 210 + s, None, HELLS, LAPIS, 0.020, spalten=True).t(s * (w / 2 - 0.39), 1.55, 0.565); a += fries(0.70, 0.13, 'gold').t(s * (w / 2 - 0.39), 0.20, 0.536) if nah() else M()
    a += block(w - 1.56, 0.62, 1.00, 205, HELLS, 0.02, 3, ohne='-x +x +y').t(0, hw - 0.31, 0) + inschrift(w - 1.70, 0.40, 215, None, HELLS, '#a04028', 0.02).t(0, hw - 0.31, 0.535); a += rundstaebe(w, hw, 0.05, 0.54) + kranz(w, 1.06, hk, 0.15).t(0, hw, 0)
    bw = (w - 1.56) / 2; bh = hw - 0.62
    for s in (-1, 1):
        a += block(bw - 0.012, bh, 0.50, 220 + s, OCKER, 0.018, 3, ohne='-y +y').t(s * bw / 2, bh / 2, 0.05)
        if nah():
            for y0, y1 in ((0.16, 0.92), (1.05, 2.60)): x0, x1 = 0.10, bw - 0.12; a += sum((zier(l, 0.045, 0.03, GOLD).r(0, 0, r_).t(s * x, y, 0.31) for l, r_, x, y in ((x1 - x0, 0, (x0 + x1) / 2, y0), (x1 - x0, 0, (x0 + x1) / 2, y1), (y1 - y0, 90, x0, (y0 + y1) / 2), (y1 - y0, 90, x1, (y0 + y1) / 2))), M())
            f = figur('schakal' if s < 0 else 'falke', 1.10, 0.05, 'federn' if s > 0 else 'sonne', stab=False); a += (f if s < 0 else f.sx()).t(s * 0.70, 1.14, 0.302); a += zeichen('djed' if s < 0 else 'was', 0.62, 0.03, TUERKIS, 'email', 0.3).t(s * 0.60, 0.23, 0.302)
        a += dreh([(0, 0), (0.115, 0), (0.135, 0.03), (0.115, 0.07), (0, 0.085)], seg(24, 10, 6), 'metall', GOLD, 1.0, laengs=False).r(90, 0, 0).t(s * 0.22, 1.30, 0.30)
    if S.art in ('voll', 'pc'): t = np.linspace(0, 1, 40); a += rohr(np.stack([-0.30 + 0.6 * t, 1.30 + 0.055 * np.sin(t * 5 * TAU), 0.44 + 0.02 * np.cos(t * 5 * TAU)], 1), 0.020, seg(8, 5, 3), 'seil', '#ffeab8')
    si = dreh(spline([(0, 0.13), (0.14, 0.12), (0.24, 0.075), (0.27, 0.0), (0, 0)], je(voll=4, pc=2, q=1)), seg(32, 14, 8), 'stein', '#c86a44', mod=lambda th, y: 1 + 0.035 * np.sin(3 * th + 1) + 0.02 * np.sin(7 * th)).r(90, 0, 0) + skarabaeus(0.26, '#ffb040', GOLD, False).t(0, 0.0, 0.10).stoff('sonne'); a.teil(si.t(0, 1.30, 0.46), (0, 1.3, 0.55), pulst(0.05, 3))
    a += block(w - 1.60, 0.10, 0.60, 230, HELLS, 0.02, 2, ohne='-y').t(0, 0.05, 0.62); a += wehenring(2.02, 0.55, 0.30, 0.26, 15)


@modell('Grabtor', 'Tor des Pharaonengrabs', G, 'SG_Grabtor', stufen=2, ao=0.4, misch=1.0, note='Zwei geböschte Pfeiler, Sturz mit Kranzgesims, drehende Sonnenscheibe')
def grabtor(a):
    for s in (-1, 1):
        x = s * 2.30; k = quaderwand(1.86, 4.45, 9, 0.80, 300 + s, neig=0.028, cm=ST).t(0, 0, 0.94) + quaderwand(1.86, 4.45, 9, 0.95, 310 + s, neig=0.028, fein=0.3, grob=True).r(0, 180, 0).t(0, 0, -0.94) + sum((quaderwand(1.88, 4.45, 9, 0.90, 320 + s + q, neig=0.0, fein=0.35, grob=True).r(0, q * 90, 0).t(q * 0.93, 0, 0) for q in (-1, 1)), M()); a += k.t(x, 0, 0); a += block(1.98, 0.24, 2.00, 330 + s, ROT, 0.03, 5, ohne='-y').t(x, 0.12, 0)
        a += inschrift(0.62, 3.2, 340 + s, None, HELLS, LAPIS, 0.022, spalten=True).r(-1.6, 0, 0).t(x, 2.30, 0.925); a += rohr([(x - s * 0.94, 0.24, 0.94), (x - s * 0.94, 4.45, 0.82)], 0.05, seg(10, 6, 4), 'stein', HELLS, zu=False) if nah() else M()
        a += fries(1.80, 0.30, 'gold').t(x, 0.52, 0.945) if nah() else M()
    a += block(6.40, 0.86, 1.80, 350, HELLS, 0.025, 6).t(0, 4.86, 0) + inschrift(5.9, 0.52, 352, None, HELLS, '#a04028', 0.024).t(0, 4.86, 0.937); a += kranz(6.36, 1.76, 0.72, 0.20).t(0, 5.28, 0)
    fe, so, fl, fr = fluegelsonne(3.6, 0.90, 0.09); a += (fe + fl + fr).t(0, 5.08, 0.93)
    st = so + (sum((platte(np.array([(-0.045, 0.36), (0.045, 0.36), (0, 0.52)]), 0.03, 0.008 if S.art == 'voll' else 0, 'metall', GOLD, 1.0).r(0, 0, k * 30) for k in range(12)), M()) if nah() else M()); a.teil(st.t(0, 5.08, 1.02), (0, 5.08, 1.05), dreht(1, (0, 0, 1)))
    a += wehe(1.5, 0.7, 0.26, 32).t(-2.4, -0.03, 1.15) + wehe(1.2, 0.6, 0.20, 33).t(2.5, -0.03, 1.1)


@modell('Kolonnade', 'Kolonnade mit Bannern', G, 'SG_Kolonnade', stufen=2, ao=0.4, misch=.9, note='Vier Papyrussäulen unter bemaltem Gebälk, drei Banner wehen')
def kolonnade(a):
    for i in range(4): a += saeule(5.50, 0.56, 20 + i, ['papyrus', 'palme', 'palme', 'papyrus'][i]).t(-5.1 + 3.4 * i, 0, 0); a += wehenring(0.68, 0.68, 0.24, 0.13, 24 + i).t(-5.1 + 3.4 * i, 0, 0)
    a += block(11.9, 0.56, 1.10, 360, ST, 0.025, 8, bahn=je(voll=0.4, pc=0.56)).t(0, 5.78, 0)
    for s in (-1, 1): a += inschrift(11.6, 0.40, 362 + s, None, HELLS, LAPIS if s > 0 else KARNEOL, 0.024).t(0, 5.78, 0.586).r(0, 0 if s > 0 else 180, 0)
    a += kranz(11.9, 1.10, 0.56, 0.18).t(0, 6.05, 0)
    for i in range(3): fahne(a, 0.92, 1.9, (-3.4 + 3.4 * i, 5.46, 0.42), [LAPIS, KARNEOL, TUERKIS][i], ['ankh', 'auge', 'skarab'][i], 40 + i, stange=False)


def fahne(a, w, h, p, c=LAPIS, bild='ankh', seed=1, stange=True, rand=GOLD, fransen=True):
    """Hängendes Tuch mit Spitze, Goldborte, gesticktem Zeichen und Fransen; weht im Shader. p = Mitte der Oberkante."""
    nx, ny = je(voll=14, pc=5, q=3, pcf=1, qf=1), je(voll=22, pc=8, q=4, pcf=2, qf=2); un = lambda x: h - 0.42 * w * np.abs(x) ** 1.0; falt = lambda x, y: 0.030 * je(voll=1, pc=1, q=0.35) * w * np.sin(x * 7 + seed) * (0.3 + 0.7 * y)
    def lage(z0, x0=-1, x1=1, y0=0, y1=1, col=None): return lambda u, v: np.stack([(x0 + (x1 - x0) * u) * w / 2, -(y0 + (y1 - y0) * v) * un(x0 + (x1 - x0) * u), falt(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v) + z0], -1)
    tx = lambda f, n, m, st, co, beid=False, g=0.0: _tuch(f, n, m, st, co, beid, g); T = _tuch(lage(0), nx, ny, 'samt', c, True)
    if nah():
        for s in (-1, 1): T = T + _tuch(lage(0.006, *((-0.98, -0.80) if s < 0 else (0.80, 0.98))), 1, ny, 'samt', rand, g=0.4)
        T = T + _tuch(lage(0.007, -0.98, 0.98, 0.02, 0.10), nx, 1, 'borte', '#ffffff', borte=(w, 0.08 * h)) + _tuch(lage(0.006, -0.98, 0.98, 0.93, 0.995), nx, 1, 'samt', rand, g=0.4); z = zeichen(bild, w * 0.62, 0.006, rand, 'samt', 0.4, 0).t(0, -h * 0.50, 0); gx = np.linspace(-1, 1, nx + 1); z.P[:, 2] += np.interp(z.P[:, 0] / (w / 2), gx, falt(gx, 0 * gx)) / 0.3 * (0.3 - 0.7 * z.P[:, 1] / h) + je(voll=0.008, pc=0.013 * w, q=0.018 * w); T = T + z   # auf dieselben Knicke wie das Tuch gelegt
        if S.art == 'voll' and fransen:
            for i in range(26): x = -0.96 + 1.92 * i / 25; y = -un(x); T = T + rohr([(x * w / 2, y, falt(x, 1)), (x * w / 2, y - 0.05 * h, falt(x, 1) + 0.004)], lambda t: 0.010 * (0.6 + 0.6 * t), 5, 'seil', KORDEL)
    if stange:
        a += rohr([(p[0] - w * 0.58, p[1] + 0.02, p[2]), (p[0] + w * 0.58, p[1] + 0.02, p[2])], 0.022 * max(1, w), seg(10, 6, 4), 'metall', GOLD, 1.0) + sum((kugel(0.042 * max(1, w), seg(14, 7, 5), 'metall', GOLD, 1.0).t(p[0] + s * w * 0.6, p[1] + 0.02, p[2]) for s in (-1, 1)), M())
    a.tuch(T.t(*p), 0.035, 3, (0, 0, 1), p[1])
def _tuch(fn, nx, ny, stoff, c, beid=False, g=0.0, borte=None):
    u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1), indexing='ij'); m = _netz_(np.asarray(fn(u, v), float), stoff, c, g)
    if borte: k = STREIFEN['borte'][3] / borte[1]; m.U = uv('borte', (u * borte[0] * k).ravel(), v.ravel(), 0.0, band=True)
    return m + M(m.P, -m.N, m.U, m.C * 0.86, m.G, m.F[:, ::-1]) if beid else m
from wueste import _netz as _nz, _vereint, _wand, _ein, _tol, _fl, _bahn
def _netz_(P, st, c, g): return _nz(P, st, c, g, None, 1.0, (0, 0, 1))


@modell('Banner', 'Wandbanner', G, 'SG_Banner', stufen=2, boden=False, ao=0.2, note='Leinen mit Goldborte, Ankh und Fransen, weht')
def banner(a): fahne(a, 1.42, 3.62, (0, 3.94, 0.06), LAPIS, 'ankh', 3); a += sum((rohr([(s * 0.60, 3.96, -0.05), (s * 0.60, 3.96, 0.06)], 0.02, seg(8, 5, 3), 'metall', GOLD2, 1.0) for s in (-1, 1)), M())


@modell('Sonnenstein', 'Sonnenstein', G, 'SG_Sonnenstein', stufen=2, ao=0.4, note='Schwebende Sonnenkugel im Strahlenkranz, Horizontring dreht')
def sonnenstein(a):
    a += staender(1.72, 1.12, 1.02, 7, NACHTS, 8); a += wehenkreis(1.24, 0.35, 0.20, 9)
    if nah(): a += sum((ankh(0.52, 0.06).t(0, 0.60, 0.905 - 0.02).r(-9, 0, 0).r(0, k * 90 + 0, 0) for k in range(4)), M()) if S.art != 'q' else M()
    s = kugel(0.42, seg(40, 16, 9), 'weiss', '#ffc258').stoff('sonne'); s = s + sum((rohr([(np.cos(w) * 0.425 * np.cos(t), np.sin(t) * 0.425, np.sin(w) * 0.425 * np.cos(t)) for t in np.linspace(-1.5, 1.5, je(voll=17, pc=9))], 0.016, seg(7, 4, 3), 'metall', GOLD, 1.0) for w in np.linspace(0, TAU, 7)[:-1]), M()) if S.art in ('voll', 'pc') else s
    a.teil(s.t(0, 3.0, 0), (0, 3.0, 0), Motion('starr', bob=0.10, bob_c=3, smin=0.96, smax=1.04, s_c=6))
    n = je(voll=24, pc=16, q=8, pcf=8, qf=6); k = dreh([(0.60, -0.045), (0.72, -0.045), (0.75, 0), (0.72, 0.045), (0.60, 0.045), (0.57, 0), (0.60, -0.045)], seg(56, 20, 10), 'metall', GOLD, 1.0, hart=30, hohl=False, laengs=False).r(90, 0, 0) + sum((platte(np.array([(-0.055, 0.73), (0.055, 0.73), (0.012, 0.93 if i % 2 else 0.86), (-0.012, 0.93 if i % 2 else 0.86)]), 0.03, 0.008 if S.art == 'voll' else 0, 'metall', GOLD, 1.0).t(0, 0, -0.015).r(0, 0, i * 360 / n) for i in range(n)), M())
    if nah(): k = k + sum((edelstein(0.032, [TUERKIS, KARNEOL, LAPIS][i % 3]).r(0, 0, 0).t(np.cos(w) * 0.66, np.sin(w) * 0.66, 0.045) for i, w in enumerate(np.linspace(0, TAU, je(voll=25, pc=13, q=7))[:-1])), M())
    a.teil(k.t(0, 3.0, 0), (0, 3.0, 0), dreht(-1, (0, 0, 1)))
    r = dreh([(0.92, 0), (1.22, 0), (1.26, 0.05), (1.22, 0.10), (0.92, 0.10)], seg(56, 20, 10), 'email', TUERKIS, 0.35, hart=30, laengs=False) + sum((platte(np.array([(-0.09, 1.24), (0.09, 1.24), (0, 1.45)]), 0.06, 0.012 if S.art == 'voll' else 0, 'metall', GOLD, 1.0).r(-90, 0, 0).t(0, 0.08, 0).r(0, i * 360 / 8 + 22.5, 0) for i in range(8)), M())
    if nah(): r = r + sum((zeichen(z, 0.20, 0.012, GOLD).r(-90, 0, 0).t(0, 0.098, 1.17).r(0, i * 30, 0) for i, z in enumerate(('sonne', 'ankh', 'auge', 'feder', 'skarab', 'was', 'stern', 'falke', 'djed', 'kobra', 'berg', 'schilf2'))), M()) if S.art != 'q' else r
    a.teil(r.t(0, 1.84, 0), (0, 1.9, 0), dreht(1)); a += dreh([(0.30, 1.72), (0.18, 1.80), (0.12, 2.10), (0.26, 2.42), (0.30, 2.48), (0.22, 2.50), (0, 2.44)], seg(24, 10, 6), 'metall', GOLD, 1.0, laengs=False)


@modell('Sonnenscheibe', 'Flügelsonne', G, 'SG_Sonnenscheibe', stufen=2, boden=False, ao=0.2, misch=1.0, note='Hängt über Toren; die Flügel heben und senken sich, die Scheibe dreht')
def sonnenscheibe(a):
    fe, so, fl, fr = fluegelsonne(6.5, 1.72, 0.16, n=17); a += fe; st = so + sum((platte(np.array([(-0.07, 0.68), (0.07, 0.68), (0, 1.02)]), 0.05, 0.012 if S.art == 'voll' else 0, 'metall', GOLD, 1.0).t(0, 0, 0.04).r(0, 0, k * 360 / 16) for k in range(16 if S.art in ('voll', 'pc') else 8)), M()); a.teil(st, (0, 0, 0), dreht(1, (0, 0, 1)))
    for s, m in ((-1, fl), (1, fr)): a.teil(m, (s * 0.60, 0, 0), pendelt(3.5, 3, (0, 0, s)))


@modell('Thron', 'Thron des Pharaos', G, 'SG_Thron', stufen=2, ao=0.4, misch=.7, note='Löwenfüße, Goldlehnen mit Pharaonenköpfen, Flügelsonne, drehender Kristall')
def thron(a):
    a += block(3.20, 0.24, 2.55, 400, ROT, 0.03, 6, ohne='-y').t(0, 0.12, 0) + block(2.66, 0.20, 2.05, 401, ST, 0.025, 5, ohne='-y').t(0, 0.34, -0.10); a += fries(2.60, 0.15, 'gold').t(0, 0.34, 0.932) if nah() else M()
    a += block(1.96, 2.62, 0.30, 402, LAPIS, 0.035, 0, 'email', g=0.35, lf=True).t(0, 1.75, -0.98); a += kranz(1.96, 0.30, 0.36, 0.11).t(0, 3.05, -0.98)
    for s in (-1, 1): a += zier(2.50, 0.07, 0.05, GOLD).r(0, 0, 90).t(s * 0.90, 1.80, -0.82) if nah() else M()
    a += (fries(1.70, 0.24, 'borte').t(0, 2.82, -0.826) + sum((zier(1.80, 0.045, 0.045, GOLD).t(0, y, -0.82) for y in (2.96, 2.68, 0.98)), M())) if nah() else M()
    fe, so, fl, fr = fluegelsonne(1.62, 0.44, 0.05); a += (fe + fl + fr + so).t(0, 2.36, -0.83); a += zeichen('skarab', 0.46, 0.03, GOLD).t(0, 1.44, -0.83) if S.art != 'qf' else M()
    a += block(1.62, 0.44, 1.10, 404, GOLD, 0.03, 0, 'metall', g=1.0, lf=True).t(0, 0.70, -0.26); a += fries(1.46, 0.28, 'gold').t(0, 0.70, 0.294) if nah() else M()
    a += kissen(1.40, 1.02, 0.24, 'samt', KARNEOL, je(voll=30, pc=10, q=5), naht=GOLD if S.art == 'voll' else None).r(-90, 0, 0).t(0, 1.02, -0.26)
    for s in (-1, 1):
        a += block(0.24, 0.80, 1.16, 406 + s, GOLD, 0.03, 0, 'metall', g=1.0, lf=True).t(s * 0.90, 1.02, -0.24) + block(0.28, 0.08, 1.24, 408 + s, LAPIS, 0.02, 0, 'email', g=0.3).t(s * 0.90, 1.45, -0.24)
        a += pharao(0.66, streifen=7, kragen=S.art == 'voll', tri=(5000, 380, 110, 30, 20), vox=0.02).t(s * 0.90, 1.44, 0.16); a += figur('mensch', 0.62, 0.02, 'federn', stab=False, rock=CREME_).r(0, s * 90, 0).t(s * 1.022, 0.70, -0.24) if S.art in ('voll', 'pc') else M()
        for z in (0.30, -0.74): a += tatze(0.20, 0.11, GOLD).t(s * 0.90, 0.44, z) if nah() else M()
    a.teil(kristall(0.085, 0.36, 6, 'aqua', '#8ff6e4').t(0, 1.94, -0.62), (0, 1.94, -0.62), Motion('starr', spin=1, bob=0.04, bob_c=3)); a += wehenring(1.62, 1.28, 0.24, 0.13, 41, (0, 40))


@modell('Treppe', 'Tempeltreppe', G, 'SG_Treppe', stufen=2, ao=0.4, misch=.7, note='Ausgetretene Stufen, Wangen mit Schrift, Sand auf den Stufen')
def treppe(a):   # führt nach −z hinauf: Fuß bei z = 0.9, Kopf bei z = −5.8, Höhe 3,5
    n = 12; h = 3.40 / n; t = 6.3 / n; g = rng(41)
    for i in range(n):
        y = i * h; z = 0.72 - i * t; k = 3 if nah() else 1; x = np.r_[-3.2, np.sort(g.uniform(-2.0, 2.0, k - 1)), 3.2] if k > 1 else np.array([-3.2, 3.2])
        for x0, x1 in zip(x[:-1], x[1:]):
            m = block(x1 - x0 - 0.008, h + 0.02, t + 0.10, 420 + i * 5 + int(x0 * 3), STEINE[int(g.integers(5))], 0.022, 2, ohne='-y -z', fein=0.55, kerbe=1.5); m = m.t((x0 + x1) / 2, y + h / 2, z - t / 2)
            if S.art == 'voll': q = np.exp(-(m.P[:, 0] / 1.2) ** 2) * (m.N[:, 1] > 0.5) * np.clip((m.P[:, 2] - (z - t * 0.8)) / (t * 0.8), 0, 1); m.P[:, 1] -= 0.022 * q
            a += m
    for s in (-1, 1):
        x = s * 3.50; w = 0.30
        for i in range(4): i0, i1 = i * 3, (i + 1) * 3; y1 = i1 * h + 0.10; z0, z1 = 0.88 - i0 * t, 0.88 - i1 * t; a += block(0.60, y1, z0 - z1 + (0.02 if i < 3 else -0.1), 480 + i + s * 9, OCKER, 0.028, 4, ohne='-y' + (' -z' if i < 3 else '')).t(x, y1 / 2, (z0 + z1) / 2); a += fries(z0 - z1 - 0.12, 0.30, 'gold').r(0, s * 90, 0).t(x + s * 0.306, y1 - 0.28, (z0 + z1) / 2) if nah() else M()
        a += (skarabaeus(0.46, GOLD, LAPIS).r(-90, 0, 0).r(0, 180, 0).t(x, 3 * h + 0.10, 0.10) if nah() else M())
    a += feld4((-3.25, 0.0, 0.62), (3.25, 0.0, 0.62), (3.25, 3.36, -5.62), (-3.25, 3.36, -5.62), 'weiss', TIEF, 9.0, 1).t(0, -0.10, -0.10)
    a += tafel(6.4, 3.40, 'mauer', ST, 0.9).r(0, 180, 0).t(0, 0, -5.68)
    for i, (x, z, s_) in enumerate(((-2.2, 0.75, 1.0), (1.7, 0.70, 0.8), (-1.2, -1.0, 0.7), (2.4, -2.1, 0.6))): k = max(0, int((0.72 - z) / t)); a += wehe(0.9 * s_, 0.32 * s_ + 0.1, 0.16 * s_, 50 + i).t(x, k * h - 0.01 if i > 1 else -0.03, z)
    for i, p in enumerate(((0.58, 0.40, -0.56), (0.67, 0.6, -0.96), (0.38, 0.40, -0.58))[: 3 if nah() else 0]): a.teil(kugel(0.045, seg(8, 5, 4), 'weiss', SANDH, sy=0.6).t(*p), p, Motion('dampf', bob=0.40, bob_c=4, smax=1.6, ph=i / 3))
    a += wehenring(3.80, 0.02, 0.40, 0.2, 52, (180, 90)).t(0, 0, 0.86) if S.art == 'voll' else M()


@modell('Pylon', 'Tempelpylon', G, 'SG_Pylon', stufen=2, ao=0.4, misch=1.0, note='Geböschte Tortürme mit Götterreliefs, Schriftbändern, Flaggenmasten und wehenden Wimpeln')
def pylon(a):
    ng = 0.045; B, D, HT = 5.2, 3.0, 9.55
    for s in (-1, 1):
        x = s * 4.40; k = quaderwand(B, HT, 16, 1.0, 500 + s, neig=ng).t(0, 0, D / 2) + quaderwand(B, HT, 16, 1.25, 506 + s, neig=ng, fein=0.25, grob=True).r(0, 180, 0).t(0, 0, -D / 2)
        k = k.kopie(); f = 1 - k.P[:, 1] * ng / (B / 2); k.P[:, 0] *= f
        se = quaderwand(D, HT, 16, 0.95, 512 + s, neig=ng, fein=0.3, grob=True); se = se.kopie(); se.P[:, 0] *= 1 - se.P[:, 1] * ng / (D / 2); k = k + se.r(0, 90, 0).t(B / 2, 0, 0) + se.r(0, -90, 0).t(-B / 2, 0, 0); a += k.t(x, 0, 0)
        o = HT * ng; b1, d1 = B - 2 * o, D - 2 * o; a += kranz(b1, d1, 0.80, 0.26).t(x, HT - 0.02, 0)
        if nah():
            for sx in (-1, 1): a += sum((rohr([(x + sx * B / 2, 0, sz * D / 2), (x + sx * (B / 2 - o), HT, sz * (D / 2 - o))], 0.085, seg(12, 6, 4), 'stein', HELLS, zu=False) for sz in ((1, -1) if S.art != 'q' else (1,))), M())
        for y, h_, gr, sd in ((8.70, 0.66, LAPIS, 520), (4.15, 0.60, KARNEOL, 524), (1.10, 0.60, LAPIS, 528)): w = B - 2 * y * ng - 0.5; a += inschrift(w, h_, sd + s, None, HELLS, gr, 0.03).r(-np.degrees(np.arctan(ng)), 0, 0).t(x, y, D / 2 - y * ng + 0.02)
        z = lambda y: D / 2 - y * ng + 0.02; fi = figur('falke' if s < 0 else 'schakal', 3.0, 0.14, 'sonne' if s < 0 else 'weiss'); a += (fi if s < 0 else fi.sx()).r(-2.5, 0, 0).t(x - s * 0.1, 4.70, z(4.7)); f2 = figur('mensch' if s < 0 else 'ibis', 2.05, 0.11, 'federn' if s < 0 else 'sonne'); a += sum(((f2 if s < 0 else f2.sx()).r(-2.5, 0, 0).t(x + q * 1.05, 1.52, z(1.52)) for q in (-1, 1)), M()) if nah() else M()
        for j in (-1, 1):
            mx = x + j * 1.45; a += dreh([(0.13, 0), (0.12, 6), (0.075, 12.9), (0, 13.0)], seg(14, 7, 5), 'eiche', '#c88a5a').t(mx, 0, 1.74); a += sum((dreh([(0.13, y), (0.155, y + 0.05), (0.13, y + 0.10)], seg(14, 7, 5), 'metall', GOLD, 1.0, laengs=False).t(mx, 0, 1.74) for y in (0.5, 3.2, 6.4, 9.6)), M()) if nah() else M(); a += kugel(0.12, seg(14, 7, 5), 'metall', GOLD, 1.0).t(mx, 12.88, 1.74) if not fern() else M()
            nx = je(voll=16, pc=6, q=3, pcf=2, qf=1); c = [KARNEOL, LAPIS][(j + 1) // 2]; un = lambda u, v: np.stack([0.08 + u * 1.62, (v - 0.5) * 0.62 * (1 - 0.72 * u) + 0.04 * np.sin(u * 7), 0.07 * np.sin(u * 8) * u], -1); m = _tuch(un, nx, je(voll=4, pc=2, q=1), 'samt', c, True)
            if nah(): m = m + _tuch(lambda u, v: un(u, v * 0.16 + 0.42) + [0, 0, 0.008], nx, 1, 'samt', GOLD, g=0.4)
            a.teil(m.t(mx, 12.42, 1.74), (mx, 12.42, 1.74), pendelt(7, 8, (0, 1, 0), ph=0.2 * j))
    a += quaderwand(3.7, 2.4, 4, 0.9, 540, neig=0).t(0, 5.05, 1.24) + quaderwand(3.7, 2.4, 4, 1.1, 541, fein=0.3, grob=True).r(0, 180, 0).t(0, 5.05, -1.24) + tafel(3.7, 2.48, 'stein', OCKER).r(90, 0, 0).t(0, 5.05, -1.24) + kranz(3.7, 2.48, 0.62, 0.20).t(0, 7.45, 0); a += inschrift(3.2, 0.44, 545, None, HELLS, KARNEOL, 0.024).t(0, 5.36, 1.26)
    fe, so, fl, fr = fluegelsonne(3.1, 0.95, 0.10); a += (fe + fl + fr + so).t(0, 6.62, 1.26)
    for s in (-1, 1): a += wehe(2.4, 0.9, 0.42, 60 + s).t(s * 4.6, -0.04, 1.75) + (wehenring(B / 2, D / 2, 0.5, 0.34, 63 + s).t(s * 4.4, 0, 0) if nah() else M())


@modell('Stufenpyramide', 'Stufenpyramide', G, 'SG_Stufenpyramide', stufen=2, ao=0.45, misch=1.0, note='Sechs geböschte Stufen aus Quadern, Prozessionstreppe, Feuer auf der Spitze')
def stufenpyramide(a):
    n = 6; hs = 1.40; B = [13.7 - i * 2.05 for i in range(n)]
    for i, b in enumerate(B):
        y = i * hs; ng = 0.14; c = [OCKER, ST][i % 2]; fa = [[OCKER, '#d29858', '#deab70', '#cc8f52'], STEINE][i % 2]
        for f in range(4):
            q = quaderwand(b, hs - 0.16, 3, 1.05, 600 + i * 9 + f, fa, neig=ng, cm=c, fein=0.35, grob=f > 0); q = q.kopie(); q.P[:, 0] *= 1 - q.P[:, 1] * ng / (b / 2); a += q.t(0, y, b / 2).r(0, f * 90, 0); b1 = b - 2 * ng * hs; bn = B[i + 1] if i + 1 < n else 0
            a += block(b1 + 0.10, 0.17, 0.40, 640 + i * 5 + f, HELLS, 0.025, 4, ohne='-y -z', fein=0.5, bahn=je(voll=0.4, pc=0.6)).t(0, y + hs - 0.085, b1 / 2 - 0.15).r(0, f * 90, 0) if nah() else feld4((-b1 / 2, y + hs - 0.16, b1 / 2), (b1 / 2, y + hs - 0.16, b1 / 2), (b1 / 2, y + hs, b1 / 2), (-b1 / 2, y + hs, b1 / 2), 'stein', HELLS, 1).r(0, f * 90, 0)
            a += feld4((-b1 / 2, y + hs - 0.005, b1 / 2), (b1 / 2, y + hs - 0.005, b1 / 2), (bn / 2, y + hs - 0.005, bn / 2), (-bn / 2, y + hs - 0.005, bn / 2), 'sand', SANDF, je(voll=0.4, pc=0.8, q=1.2, pcf=2), 1).r(0, f * 90, 0)
            if S.art in ('voll', 'pc') and i < 5: a += wehe(b * 0.22, 0.26, 0.24, 700 + i * 4 + f).t((-1) ** f * b * 0.18, y + hs - 0.02, (b1 + bn) / 4 + 0.08).r(0, f * 90, 0)
    st = je(voll=28, pc=28, q=14, pcf=7, qf=4); y1 = n * hs
    for i in range(st):   # Treppe mit Wangen
        h = y1 / st; z = 7.18 - i * (7.18 - 1.70) / st; a += block(2.30, h + 0.02, 0.50 if nah() else 0.9, 760 + i, HELLS, 0.018, 2, ohne='-y -z -x +x', fein=0.45).t(0, (i + 0.5) * h, z - (0.25 if nah() else 0.45))
    for s in (-1, 1):
        p = [(s * 1.35, -0.0, 7.30), (s * 1.35, y1 + 0.1, 1.72)]; L = np.hypot(y1 + 0.1, 5.58); w = np.degrees(np.arctan2(y1 + 0.1, 5.58)); a += block(0.42, 0.55, L, 790 + s, ST, 0.03, 6, ohne='-y -z', bahn=je(voll=0.4, pc=0.56)).r(w, 0, 0).t(s * 1.36, (y1 + 0.1) / 2 + 0.05, 4.46); a += fries(L * 0.92, 0.26, 'gold').r(0, s * 90, 0).r(w, 0, 0).t(s * 1.578, (y1 + 0.1) / 2 + 0.05, 4.46) if nah() else M()
    a += dreh(spline([(0, 0), (0.75, 0), (0.62, 0.10), (0.50, 0.28), (0.72, 0.52), (1.02, 0.72), (1.10, 0.86), (1.02, 0.88), (0.90, 0.70), (0, 0.55)], je(voll=3, pc=2, q=1), (1, 6, 7)), seg(40, 14, 8), 'metall', GOLD, 1.0, laengs=False).t(0, y1, 0); feuer(a, (0, y1 + 0.66, 0), 0.82, 1.45, 77, funken=2); a += friesring(0.62, y1 + 0.42, 0.22, 'gold', je(voll=36, pc=14, q=8), 0.80) if nah() else M()
    a += wehenring(6.95, 6.95, 0.8, 0.45, 80, (0, 14))
