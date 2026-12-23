"""Baukasten, Teil zwei: Kopfbedeckungen, Schultern, Rüstung, Stabköpfe und das Schwebende über der linken Hand."""
from prunk import *
from prunk import _schulter, _motiv, _flocke, _falten, _umachse
from figur import _stern3
import tiergesicht as TG


# ------------------------------------------------------------------ Köpfe der zehn Magier ohne Hut (Gesicht, Haar, Bart)
def grund_aldren(w, HA='#eab08a', HW='#eceaf0', bart_=.50, iris='#3f8fe8', brau=None, voll=False, **k):
    g = kopf(w, HA, 1.0, nase='knolle', nr=.98, iris=iris, mund=.012, braue=brau or HW, bd=1.35, bw=8, bh=.010, wk=.50, offen=.95, **k); g.malen.append(lambda P, C, N, g: _falten(w, P, C)); haarkranz(w, HW, y=-.015, l=.17 if not voll else .34, n=19, r=.225, dick=.036, hoch=.17); voll and haarkappe(w, HW, vorn=.10); bart(w, HW, bart_, 1.02, .42, n=21)
def grund_brann(w, HA='#e09a70', HR='#d8601c', HD='#a83c10', iris='#4aa8a0', glueht=False, zoepfe=True):
    p = w.p; H = w.H if hasattr(w, 'H') else None; kopf(w, HA, 1.0, breit=1.08, kinn=1.15, nase='knolle', nr=1.12, iris=iris, mund=.014, braue=HR, bd=1.75, bw=2, bh=.008, wk=.62, wange='#e05a40', offen=.95); H = w.H
    haarkranz(w, HR, y=-.01, l=.15, n=17, r=.232, dick=.038, hoch=.15); b = bart(w, HR, .46, 1.10, .22, n=21, c2=HD)
    if zoepfe:
        for s in (1, -1): zopf(b, ['Bart', 'Bart2', 'Bart2'], [H(s * .085, -.24, .190)[:3], H(s * .092, -.38, .225)[:3], H(s * .088, -.52, .222)[:3]], .030, HR, farbe(HR, 1.5)); q = V3(*H(s * .088, -.53, .222)[:3]); w.teil(reif(q, (0, 1, 0), .022, .040, .009, p['M'], 14), 'Bart2'); b.kette('Bart2', [(*(q - V3(0, .01, 0)), .018), (*(q - V3(0, .08, 0)), .005)], HR, k=.006)
    if glueht: y0 = w.C0[1] - .22; b.malen.append(lambda P, C, N, g: misch(C, p['G'], .85 * maske(P[:, 1], y0 - .02, y0 - .30))); b.glut = lambda P, C, N, g=None: lin(p['G']) * maske(P[:, 1], y0, y0 - .30)[:, None] * np.clip(C.mean(1, keepdims=True) * 1.8, 0, 1)
def lohe(w, c0=None, c1=None, hoch=1.0, tief=1.0):
    """Flammenhaar wie bei Kael, Höhe wählbar."""
    p = w.p; H = w.H; c0, c1 = c0 or p['L'], c1 or p['A']; g = w.g('lohe', 'fell', anteil=.8, vox=.009, k=.014, amp=.9, mass=.8, saum=.2); w.knochen('Haar1', 'Head', H(0, .24, -.03)[:3], (300, 14, 0)); w.knochen('Haar2', 'Haar1', H(0, .37 * hoch, -.08)[:3], (190, 9, 0)); w.spitze['Haar2'] = V3(0, .17 * hoch, -.08); r = np.random.default_rng(4)
    for j in range(5):
        for i in range(7): x = (i - 3) / 3 * (.150 - .012 * j); z = .135 - .085 * j; l = hoch * (.27 - .035 * abs(j - 1.5)) * (1 - .42 * abs(i - 3) / 3) * r.uniform(.82, 1.12); y0 = .045 + np.sqrt(max(0, 1 - (x / .245) ** 2 - ((z + .022) / .24) ** 2)) * .215; dx = x * 1.5 + r.uniform(-.03, .03); straehne(g, ['Head', 'Haar1', 'Haar2'], [H(x, y0 - .025, z, .036), H(x * 1.12 + r.uniform(-.01, .01), y0 + l * .34, z - .012, .040), H(dx * .92, y0 + l * .72, z - .060 * tief, .026), H(dx * .74, y0 + l * 1.05, z - .115 * tief, .004)], c0 if (i + j) % 2 else c1, .012, 1, .8)
    y1 = w.C0[1] + .20; g.malen.append(lambda P, C, N, g: misch(misch(C, p['G'], .85 * maske(P[:, 1], y1 + .08, y1 + .26)), p['GH'], .8 * maske(P[:, 1], y1 + .20, y1 + .36))); g.glut = lambda P, C, N, g=None: lin(p['G']) * (.10 + .75 * maske(P[:, 1], y1, y1 + .26))[:, None] * np.clip(C.mean(1, keepdims=True) * 1.7, 0, 1)
def grund_kael(w, HA='#a8543a', HR='#2a1618', iris='#ffb020', risse=True, bart_=True, breit=1.04, haar=True):
    p = w.p; kopf(w, HA, 1.0, breit=breit, kinn=1.1, nase='kraft', ohr=.62, iris=iris, mund=.014, braue=HR, bd=1.5, bw=-9, bh=.006, wk=.22, wange='#d8502a', lippe=farbe(HA, .5), schatten=farbe(HA, .35), leucht=.8, muster=lambda q, C, N: misch(C, p['L'], .85 * risse * maske(np.abs(np.abs(q[:, 0]) - .118 - .25 * (q[:, 1] + .07)), .0065, .004) * maske(q[:, 1], -.13, -.11) * maske(q[:, 1], -.02, -.04) * maske(q[:, 2], .02, .06))); H = w.H
    if haar: haarkappe(w, HR, vorn=.08, dick=.028); haarkranz(w, HR, y=.0, l=.15, n=15, r=.226, dick=.032, von=78, bis=282, hoch=.14)
    if bart_:
        b = haargruppe(w, 'bart'); w.knochen('Bart', 'Kiefer', H(0, -.18, .14)[:3], (190, 11, .6)); w.spitze['Bart'] = V3(0, -.12, 0)
        for i in range(7): u = (i - 3) / 3; straehne(b, ['Kiefer', 'Bart'], [H(u * .060, -.158 + .012 * u * u, .165 - .02 * abs(u), .017), H(u * .046, -.215, .182 - .02 * abs(u), .018), H(u * .008, -.315 + .05 * abs(u), .165, .003)], HR if i % 2 else farbe(HR, 1.8), .006)
def _dame(w, HA, **k):
    e = dict(breit=.90, kinn=.70, nase='stups', auge=1.06, offen=.86, mb=.80, mund=.021, bd=.70, bw=7, bh=.011, wimpern=True, wk=.40, hals=.070); e.update(k); return kopf(w, HA, .98, **e)
def grund_niva(w, HA='#f6d2c2', HW='#f0f0fa', c2='#c4c8e4', iris='#4aa8e8', lang=.74, straehnen=True, **k):
    _dame(w, HA, **{**dict(ohr=1.0, iris=iris, braue=farbe(HW, .72), wange='#f07a88', lippe='#d8607a', lidc='#d8b0c8', schatten='#a06070'), **k}); H = w.H; langhaar(w, HW, lang, c2=c2) if lang else haarkranz(w, HW, l=.24, n=15, von=78, bis=282, hoch=.14, c2=c2); g = haarkappe(w, HW, vorn=.06, c2=c2)
    if straehnen:
        for s in (1, -1):
            for j in range(3): x = .196 + .016 * j; straehne(g, ['Head'] * 3, [H(s * .13, .20, .115 - .03 * j, .026), H(s * x, .06, .120 - .045 * j, .032), H(s * (x + .012), -.16, .130 - .045 * j, .031), H(s * (x - .015), -.42 + .05 * j, .165 - .05 * j, .005)], HW if j % 2 else c2, .010, 1, .62)
def grund_sylva(w, HA='#b4734a', HR='#7a3420', iris='#58c070', zopf_=True, lang=0, c2=None, muster=None, **k):
    p = w.p; _dame(w, HA, **{**dict(nr=1.1, ohr=1.15, iris=iris, auge=1.05, braue=farbe(HR, .7), wange='#e06a4a', lippe='#a84a3a', hals=.072, schatten=farbe(HA, .45), muster=muster or (lambda q, C, N: misch(C, p['L'], .75 * maske(np.abs(np.linalg.norm(np.stack([np.abs(q[:, 0]) - .125, q[:, 1] + .055], 1), axis=1) - .020), .0045, .002) * maske(q[:, 2], .04, .08)))), **k}); H = w.H; haarkappe(w, HR, vorn=.13, scheitel=.04, c2=c2)
    if lang: langhaar(w, HR, lang, c2=c2)
    else: haarkranz(w, HR, y=.0, l=.22, n=15, r=.230, von=80, bis=280, dick=.034, hoch=.14, c2=c2)
    if zopf_:
        g = haargruppe(w, 'haar'); a, b = ('Haar3', 'Haar4') if lang else ('Haar1', 'Haar2'); w.knochen(a, 'Head', H(.20, -.12, .10)[:3], (170, 10, .8)); w.knochen(b, a, H(.215, -.34, .155)[:3], (130, 8, .8)); w.spitze[b] = V3(0, -.22, 0); zopf(g, ['Head', a, a, b, b], [H(.185, .06, .080)[:3], H(.222, -.08, .115)[:3], H(.225, -.24, .175)[:3], H(.205, -.42, .200)[:3], H(.190, -.56, .195)[:3]], .038, HR, c2); q = V3(*H(.190, -.57, .195)[:3]); w.teil(reif(q, (0, 1, 0), .022, .030, .008, p['M'], 14), b); g.kette(b, [(*(q - V3(0, .01, 0)), .020), (*(q - V3(0, .09, 0)), .004)], HR, k=.006)
def grund_vesper(w, HA='#9a5c3e', HR='#2e1c2e', c2='#442a48', iris='#c868e8', zopf_=True, lang=0, **k):
    p = w.p; _dame(w, HA, **{**dict(nr=1.05, ohr=.95, iris=iris, braue=farbe(HR, .7), bd=.75, bw=4, wk=.30, wange='#d85a5a', lippe='#a83a5a', lidc=farbe(p['A'], .75), schatten='#5a2a24'), **k}); H = w.H; haarkappe(w, HR, vorn=.24, c2=c2, scheitel=-.05)
    if lang: langhaar(w, HR, lang, c2=c2)
    else: haarkranz(w, HR, y=-.0, l=.26, n=15, r=.230, von=76, bis=284, dick=.034, hoch=.14, c2=c2)
    if zopf_:
        g = haargruppe(w, 'haar'); a, b = ('Haar3', 'Haar4') if lang else ('Haar1', 'Haar2'); w.knochen(a, 'Head', H(-.20, -.12, .10)[:3], (170, 10, .8)); w.knochen(b, a, H(-.215, -.36, .150)[:3], (130, 8, .8)); w.spitze[b] = V3(0, -.24, 0); zopf(g, ['Head', a, a, b, b], [H(-.185, .06, .080)[:3], H(-.222, -.08, .115)[:3], H(-.225, -.26, .170)[:3], H(-.205, -.46, .190)[:3], H(-.190, -.62, .180)[:3]], .038, HR, c2); q = V3(*H(-.190, -.63, .180)[:3]); w.teil(reif(q, (0, 1, 0), .022, .030, .008, p['M'], 14), b); g.kette(b, [(*(q - V3(0, .01, 0)), .020), (*(q - V3(0, .09, 0)), .004)], HR, k=.006)
    ohrring(w, .258, -.045, -.004)
def grund_naia(w, HA='#4fb4ac', HR='#12465e', c2='#1c7480', iris='#38d8c8', kamm=True, ohrflossen=True, lang=.66, f0=None, f1=None, schuppe='#a4f0d8'):
    p = w.p; f0, f1 = f0 or p['A'], f1 or p['L']
    def schuppen(q, C, N): z = S3.zellen(q, 42, 5); a = np.abs(q[:, 0]); m = maske(a, .13, .19) * .55 + .35 * maske(q[:, 1], .10, .16); C = misch(C, schuppe, m * maske(z[:, 0], .30, .12)); return misch(C, '#e8fff4', .95 * sum(maske(np.linalg.norm(np.stack([a - x, q[:, 1] - y], 1), axis=1), .0085, .005) for x, y in ((.110, -.055), (.138, -.045), (.126, -.075), (.155, -.062))) * maske(q[:, 2], .04, .08))
    _dame(w, HA, ohr=0, iris=iris, auge=1.08, braue=farbe(HR, .7), bw=6, wange='#6a80d8' if lin(HA)[0] < lin(HA)[1] else '#e87a9a', lippe='#c8587a', schatten=farbe(HA, .4), muster=schuppen); H = w.H; langhaar(w, HR, lang, c2=c2); g = haarkappe(w, HR, vorn=.05, c2=c2)
    for s in (1, -1):
        for j in range(3): x = .198 + .014 * j; straehne(g, 'Head', [H(s * .13, .20, .105 - .03 * j, .026), H(s * x, .05, .110 - .045 * j, .032), H(s * (x + .018), -.15, .120 - .045 * j, .030), H(s * (x + .004), -.34 + .04 * j, .150 - .05 * j, .005)], HR if j % 2 else c2, .010, 1, .62)
        if ohrflossen: flosse(w, 'Head', [H(s * .205, .055, -.030)[:3], H(s * .212, -.075, -.020)[:3]], [(s * .95, .62, -.45), (s * 1, .28, -.42), (s * 1, -.05, -.40), (s * .9, -.35, -.36)], (.24, .23, .19, .14), f0, f1)
        flosse(w, f'Elbow{s}', [w.P[f'Elbow{s}'] + V3(s * .055, .045, -.055), w.P[f'Elbow{s}'] * .6 + (w.handR if s < 0 else w.handL) * .4 + V3(s * .055, .02, -.055)], [(s * .75, .5, -.8), (s * .7, .2, -.9), (s * .6, -.1, -.8)], (.18, .17, .12), f0, f1)
    if kamm: flosse(w, 'Head', [H(0, .195, .130)[:3], H(0, .265, .020)[:3], H(0, .235, -.110)[:3], H(0, .130, -.215)[:3]], [(0, 1, .30), (0, 1, .02), (0, .95, -.30), (0, .80, -.62), (0, .5, -.9), (0, .15, -1)], (.13, .20, .23, .21, .17, .11), f0, f1)
def grund_tiko(w, F='#ec6a1c', FH='#fff2dc', FD='#4a2018', iris='#f0a81c', ohren=1.0, haube=False): return TG.fuchs(w, F, FH, FD, iris, ohren, haube)
def schwaenze(w, n=2, F='#ec6a1c', FH='#fff2dc', brennt=False, gr=1.0, ringe=True):
    """Fuchsschwänze als Fächer (bis neun); brennt: Spitzen aus Feuer."""
    p = w.p; t = w.g('schwanz', 'fell', anteil=1.0 if n < 4 else 2.0, vox=.011 if n < 4 else .013, k=.03, amp=1.5, mass=.8, saum=.22)
    for i in range(n):
        a = D2((i - (n - 1) / 2) * (150 / max(n, 3) if n > 2 else 95)); e = V3(np.sin(a), np.cos(a), 0); lagen = -.03 * (i % 2); d = .72 if n > 2 else 1; B0 = V3(0, .45, -.15); P_ = [B0, B0 + V3(e[0] * .14, -.03, -.17), B0 + (e * [.34, .20, 1] + V3(0, .02, -.30 + lagen)) * gr, B0 + (e * [.58, .46, 1] + V3(0, .04, -.36 + lagen)) * gr, B0 + (e * [.74, .74, 1] + V3(0, .04, -.30 + lagen)) * gr, B0 + (e * [.76, .98, 1] + V3(0, .04, -.22 + lagen)) * gr]; R = np.array((.040, .075, .110, .110, .078, .010)) * d * gr
        kn = ['Tail']; [kn.append(w.knochen(f'Sw{i}_{j}', kn[-1], P_[j + 1], (150 - 18 * j, 9 - j * .8, .15))) for j in range(4)]; w.spitze[kn[-1]] = P_[5] - P_[4]; cc = [F, F, F, FH, FH]; t.kette(kn, [(*q, r) for q, r in zip(P_, R)], cc, k=.03); d1 = norm(P_[4] - P_[3]); o = norm(np.cross(d1, V3(0, 0, 1))); [t.kette(kn[3], [(*(P_[3] + o * s * .05 * gr), .045 * d * gr), (*(P_[4] + o * s * .09 * gr), .034 * d * gr), (*(P_[4] + d1 * .10 * gr + o * s * .11 * gr), .004)], FH, k=.02) for s in (1, -1)]
        if brennt: fl = w.knochen(f'Flamme{i + 5}', kn[-1], P_[5] - d1 * .07); flammen(w, P_[5] - d1 * .06, fl, .24 * gr, .055 * gr, 6, norm(P_[5] - P_[4]), i)
        if ringe: w.teil(reif(P_[1] * .5 + P_[2] * .5, P_[2] - P_[1], R[1:3].mean() * 1.04, .030, .011, p['M'], 22), kn[1])
        for j, k in enumerate(kn[1:]): w.takt.append(lambda c, k=k, j=j, i=i: w.dazu(c, k, lambda q, m=runden(w, c, .53): (5 * sin(q * TAU * m + i * .9 - j * .7), 5 * sin(q * TAU * m + i - j * .6), (8 + 3 * j) * sin(q * TAU * m + i * .8 - j * .75))))
def ohrentakt(w): w.takt.append(lambda c: [w.dazu(c, f'Ohr{s}', lambda p, s=s, m=runden(w, c, .53): (0 * p, 0 * p, s * (2 * sin(p * TAU * m) - 20 * np.exp(-((p - .42 + .1 * s) / .022) ** 2) - 14 * np.exp(-((p - .47 + .1 * s) / .018) ** 2)))) for s in (1, -1)] if 'Ohr1' in w.P else None)
def grund_corvin(w, F='#2c2838', F2='#4c3a6a', iris='#b478f0', brille=True, schnabel=1.0, sc='#e8c890', scheibe=None):
    p = w.p; g = TG.rabe(w, F, F2, iris, schnabel, sc, scheibe, -.02); H = w.H
    for s in (1, -1) if brille else (): c = a3(H(s * .115, .022, .220)[:3]); d = norm(V3(s * .30, .02, 1)); w.teil(reif(c, d, .069, .0095, .0065, p['M'], 64, vorn=(0, 1, 0)), 'Head'); w.teile[-1].update(lupe=(c, 2.2), eigen=340); w.zier([c + V3(s * .066, .010, -.015), H(s * .205, .040, .130)[:3], H(s * .222, .045, .02)[:3]], .0050, 'Head', p['M'])
    if brille: w.zier([a3(H(x, .040 + .024 * (1 - (x / .046) ** 2), .232)[:3]) for x in (-.046, -.023, 0, .023, .046)], .0060, 'Head', p['MH'])
    return g
def schopf(w, F, F2, n=16, l=.24):
    """Federhaube am Hinterkopf."""
    for L_ in range(3):
        for i in range(n): a = D2(70 + 220 * i / (n - 1)); e = V3(np.sin(a), 0, np.cos(a)); q = kopfp(w, *(e * .205 + V3(0, .10 - .085 * L_, -.02))); w.teil(blatt3(q, e * .8 + V3(0, .40 - .42 * L_, 0), (0, 1, 0), l * (1 - .1 * L_), .078, F, F2 if (i + L_) % 3 else w.p['L'], 'lanze', 6, .2, .25, .05, 'halm', zick=.06), 'Head', rund=False)
def grund_orin(w, F='#3c3450', F2='#6a5a74', iris='#40d8c8', ohr=1.0):
    g = TG.schakal(w, F, F2, iris, ohr)
    for s in (1, -1): b0 = w.P[f'Ohr{s}']; o = w.spitze[f'Ohr{s}']; w.teil(reif(b0 + o * .52, o, .052, .022, .009, w.p['M'], 20, .62), f'Ohr{s}')
    return g
def nemes(w, c0=None, c1=None, stirn='scheibe', mensch=False):
    """Königskopftuch mit Streifen; stirn: 'scheibe', 'kobra' oder ''; mensch: Haube um die runde Stirn weiter nach vorn gezogen."""
    p = w.p; H = w.H; c0, c1 = c0 or p['A'], c1 or p['B']; n = w.g('nemes', 'stoff', anteil=1.0, vox=.010, k=.016, amp=.8); n.ei('Head', H(0, .060, -.040), (.236, .226, .222), c0, None, .03); mensch and n.ei('Head', H(0, .055, -.015), (.243, .232, .262), c0, None, .02); vz = .030 * mensch; n.ei('Head', H(0, -.020, .150), (.182, .175, .235), c0, None, .012, 1); w.knochen('Haar1', 'Head', H(.21, -.10, .06)[:3], (240, 14, .5)); w.knochen('Haar2', 'Head', H(-.21, -.10, .06)[:3], (240, 14, .5)); [w.spitze.__setitem__(k_, V3(0, -.30, .03)) for k_ in ('Haar1', 'Haar2')]
    for s in (1, -1): K_ = 'Haar1' if s > 0 else 'Haar2'; n.kette(['Head', K_, K_], [H(s * .175, .120, .020, .060), H(s * .238, -.060, .040, .066), H(s * .215, -.260, .110, .060), H(s * .175, -.420, .160, .046)], c0, sx=1.0, sy=.50, seite=(1, 0, .55), k=.03); n.quader(K_, H(s * .175, -.50, .160)[:3], (.12, .065, .09), .004, c0, None, .006, 1); q = a3(H(s * .178, -.415, .155)[:3]); w.teil(reif(q, (s * -.12, 1, -.14), .056, .030, .010, p['M'], 24, .60, vorn=(.55 * -s, 0, 1)), K_)
    w.knochen('Haar3', 'Head', H(0, -.20, -.215)[:3], (220, 14, .5)); w.spitze['Haar3'] = V3(0, -.24, -.05); n.kette(['Head', 'Haar3', 'Haar3'], [H(0, -.02, -.170, .170), H(0, -.200, -.215, .142), H(0, -.330, -.245, .092), H(0, -.440, -.270, .040)], c0, sy=.46, k=.03); n.malen.append(lambda P, C, N, g: misch(C, c1, .95 * maske(np.abs((((P[:, 1] - w.C0[1]) * 15 + 2.6 * np.abs(P[:, 0] - w.C0[0])) % 1) - .5), .30, .22) * (1 - maske(P[:, 1] - w.C0[1], .20, .24)))); n.fein = lambda P, g: (.0040 * np.cos(((P[:, 1] - w.C0[1]) * 15 + 2.6 * np.abs(P[:, 0])) * TAU), np.ones((len(P), 1)))
    T = D2(np.arange(0, 360, 6)); L = a3([H(np.sin(a) * (.243 if mensch else .236), .108 + .040 * np.cos(a), np.cos(a) * (.262 if mensch and np.cos(a) > 0 else .222) - (.015 if mensch and np.cos(a) > 0 else .026))[:3] for a in T]); w.teil(rohr(glattbahn((lambda Q, N: Q + N * .006)(*n.fertig().drauf(L, .005, 8)), 1.8, True), .0140, 10 / S.q, 'metall', p['M'], geschlossen=True), 'Head')
    if stirn == 'scheibe': c = kopfp(w, 0, .240, .175); scheibe(w, 'Head', c, norm(V3(0, .28, 1)), .080); [w.teil(blatt3(c + V3(s * .06, -.05, 0), (s * 1, .85, -.05), (0, .28, 1), .17, .050, p['M'], p['MH'], 'lanze', 7, .2, -.35, .08, 'metall'), 'Head', rund=False) for s in (1, -1)]
    if stirn == 'kobra':   # Uräus: S-Bogen aus dem Stirnband, aufgestellter Halsschild mit Rippen und Edelstein
        g = w.g('kobra', 'schuppen', anteil=.7, vox=.0055, k=.010, amp=.4, mass=.3); L = [kopfp(w, 0, y, z + vz) for y, z in ((.150, .190), (.190, .224), (.232, .236), (.275, .214), (.318, .200), (.352, .212))]; g.kette('Head', [(*q, r) for q, r in zip(spline(L, 3), np.linspace(.026, .019, 16))], p['M'])
        g.ei('Head', H(0, .292, .204 + vz), (.060, .066, .0150), p['M'], None, .012); [g.ei('Head', H(s * .034, .300, .212 + vz), (.020, .042, .0085), p['A'], None, .004) for s in (1, -1)]; w.edel('Head', kopfp(w, 0, .284, .226 + vz), (0, .1, 1), (0, 1, 0), .018, .027, .011)
        schlangenkopf(w, g, 'Head', Ort(L[-1], (0, -.05, 1), (0, 1, 0), .13), p['M'], p['MH'])
def scheibe(w, kn, c, d, r, leuchten=.7):
    """Runde Lichtscheibe in Goldfassung."""
    p = w.p; d = norm(a3(d)); A = np.stack(achsen(d)[1:] + achsen(d)[:1], 1); w.teil(dreh([(0, -.014), (r, -.014), (r * 1.18, -.004), (r * 1.18, .008), (r, .016), (0, .016)][::-1], 32, 'metall', p['M'], hart=40).r(90, 0, 0).mat(A).t(*c), kn); w.teil(kugelteil((0, 0, 0), (r * .86, r * .86, r * .34), '#ffffff', 20).mat(A).t(*(c + d * .010)), kn, glas(w, c + d * .010, r * .86), leucht(w, leuchten))


# ------------------------------------------------------------------ Kopfbedeckungen
def horn(w, kn, L, r, c='#3a2020', c1='#fff4d8', ringe=(.2,), name='horn', glut=False, ab=.75):
    """Gewundenes Horn mit Rillen und Goldringen."""
    p = w.p; g = w.g(name, 'knochen', anteil=.7, vox=.009, k=.010, amp=1.0, mass=.7, saum=.1); Q = spline(a3(L), 5); t = np.linspace(0, 1, len(Q)); g.kette(kn, [(*q, r * (1 - x) ** ab + .004) for q, x in zip(Q, t)], [lin(c) * (1 - x ** 1.4) + lin(c1) * x ** 1.4 for x in t[:-1]]); B0 = Q[0]
    if not g.fein: g.fein = lambda P, g, B0=B0: (.0045 * np.sin(np.linalg.norm((P - w.C0) * [1, 1, 1], axis=1) * 165), (1 + .16 * np.sin(np.linalg.norm(P - w.C0, axis=1) * 165))[:, None])
    for x in ringe: i = min(len(Q) - 2, int(x * (len(Q) - 1))); w.teil(reif(Q[i], Q[i + 1] - Q[i], r * (1 - x) ** ab * 1.05, .034, .012, p['M'], 22), kn)
    if glut: g.glut = lambda P, C, N, g=None: lin(p['G']) * (.8 * maske(np.linalg.norm(P - w.C0, axis=1), .42, .75) * maske(np.sin(np.linalg.norm(P - w.C0, axis=1) * 165), -.2, -.8))[:, None]
def krone(w, art='zacken', n=13, hoch=.18, y=.150, R=.226, von=-180, bis=180, zack=(1, .62), kipp=-.12, edel=True, nach=.26):
    """Kronreif mit Aufsätzen: zacken, kristall, koralle, flamme, stern, blatt, dorn, perle."""
    p = w.p; k = w.kk; voll = bis - von >= 360; w.teil(reif(kopfp(w, 0, y, -.015), (0, 1, kipp), R * k * .985, .036, .012, p['M'], 44, 1.0), 'Head'); [w.teil(kugelteil(kopfp(w, np.sin(a) * (R + .012), y - .002 - kipp * np.cos(a) * -.2 * 0, np.cos(a) * (R + .008) - .015), .0085, p['MH'], 7, 'metall'), 'Head') for a in D2(np.arange(15, 360, 30))]; g = w.g('koralle', 'stein', anteil=.7, vox=.008, k=.010, amp=.6, mass=.35) if art == 'koralle' else None
    for i in range(n):
        a = D2(von + (bis - von) * i / (n if voll else n - 1)); e = V3(np.sin(a), 0, np.cos(a)); vo = .5 + .5 * np.cos(a); l = hoch * (zack[0] if i % 2 == 0 else zack[1]) * (.62 + .38 * vo); q = kopfp(w, *(e * (R - .004) + V3(0, y + .008 + .010 * vo, -.017))); d = e * nach + V3(0, 1, 0); f = q + d * l * k
        if art == 'zacken': w.teil(blatt3(q, d, e, l * k, .070 * k, p['M'], p['MH'], 'lanze', 5, .20, 0, .08, 'metall'), 'Head', rund=False); w.teil(kugelteil(f, .0125 * k, p['GH'] if i % 2 == 0 else p['MH'], 10, 'weiss' if i % 2 == 0 else 'metall'), 'Head', None, leucht(w) if i % 2 == 0 else None); w.edel('Head', q + d * l * .26 + e * .010, e + V3(0, .1, 0), (0, 1, 0), .012, .019, .010) if i % 2 == 0 else None
        elif art == 'kristall': w.teil(kris(q, f, (.030 if i % 2 == 0 else .022) * k, 6, p['G'], '#ffffff', .45, .8), 'Head', None, leucht(w, .5), rund=False)
        elif art == 'dorn': w.teil(dorn(q, f, .020 * k, p['M'], p['MH'], (e[2] * .10, 0, -e[0] * .10), 7, 5, 'metall'), 'Head')
        elif art == 'flamme': flammen(w, q + V3(0, .01, 0), 'Head', l * .9, .030, 4, d, i)
        elif art == 'stern': w.teil(rohr([q, f], .0055, 5, 'metall', p['M']), 'Head'); A = np.stack([np.cross(V3(0, 1, 0), e), V3(0, 1, 0), e], 1); [w.teil(_stern3(.036 if i % 2 == 0 else .024, .014, 5, p['GH']).mat(A * [1, 1, s]).t(*f), 'Head', None, leucht(w), rund=False) for s in (1, -1)]
        elif art == 'blatt': w.teil(blatt3(q, d, e, l * k, .075, p['D'], p['L'] if i % 2 else p['A'], 'spitz', 6, .25, -.15, .05), 'Head', rund=False)
        elif art == 'perle': [w.teil(kugelteil(q + d * l * t, r_, '#fff6ff', 9), 'Head') for t, r_ in ((.2, .016), (.55, .012), (.85, .008))]
        elif art == 'koralle':
            m = q + d * l * .45; x = np.cross(e, V3(0, 1, 0)); g.kette('Head', [(*q, .017), (*m, .014), (*f, .006)], p['A']); [g.kette('Head', [(*m, .012), (*(m + (d * .35 + x * s * .45) * l * .7), .010), (*(m + (d * .80 + x * s * .55) * l * .8), .005)], p['L'], k=.008) for s in (1, -1)]; g.glut = lambda P, C, N, g=None: lin(p['G']) * (.35 * maske(P[:, 1], w.C0[1] + .28, w.C0[1] + .42))[:, None]
    if edel: w.edel('Head', kopfp(w, 0, y + .012, R + .006), (0, .1, 1), (0, 1, 0), .026, .038, .016)
def geweih(w, c0='#8a5a34', c1='#ecd8a4', gr=1.0, deko=None, glut=False, eis=False, name='geweih'):
    """Vielendiges Geweih; deko(q, richtung, i) hängt Blüten, Blätter oder Eis an die Enden."""
    p = w.p; H = lambda x, y, z: kopfp(w, x, y, z); h = w.g(name, 'rinde', anteil=.9, vox=.009, k=.012, amp=.4 if eis else .8, mass=.5, saum=.1); sg = lambda s, L: [H(s * x * (1 if j == 0 else gr if j else 1), .195 + (y - .195) * gr, z) for j, (x, y, z) in enumerate(L)]
    for s in (1, -1):
        St = sg(s, [(.115, .195, .01), (.200, .320, -.02), (.320, .420, -.05), (.420, .560, -.03), (.430, .720, .02)]); Q = spline(a3(St), 4); t = np.linspace(0, 1, len(Q)); mal = lambda x: lin(c0) * (1 - x) + lin(c1) * x; h.kette('Head', [(*q, .038 * (1 - x) ** .8 + .005) for q, x in zip(Q, t)], [mal(x) for x in t[:-1]])
        for j, (i, d, l) in enumerate(((3, (.15, .5, .85), .22), (6, (.85, .25, .45), .24), (8, (-.15, .95, .15), .24), (10, (.80, .5, .10), .22), (11, (-.35, .85, -.25), .20))): q = Q[i]; e = q + norm(V3(s * d[0], d[1], d[2])) * l * gr; m = (q + e) / 2 + V3(s * .015, -.02, .01); h.kette('Head', [(*q, .020), (*m, .015), (*e, .004)], [mal(.4), mal(1.0)]); deko and deko(e, norm(e - m), j, s)
        deko and deko(Q[-1], norm(Q[-1] - Q[-3]), 9, s)
    if glut: h.glut = lambda P, C, N, g=None: lin(p['G']) * (glut * maske(P[:, 1], w.C0[1] + .22, w.C0[1] + .62) * (.5 + .5 * np.sin(P[:, 1] * 70 + P[:, 0] * 40)))[:, None]
def huttop(w, y, kipp, x=0, z=-.012): A = rotm_(kipp); return Ort(kopfp(w, x, y, z), A @ V3(0, 0, 1), A @ V3(0, 1, 0), w.kk)
def krempe(w, o, R0, br, form, c, innen=None, r=.0095, kn='Head', rand=None):
    """Krempe: form(t, v) -> Höhe; t = Winkel (0 vorn)."""
    p = w.p; f = lambda u, v: (lambda t, R: np.stack([np.sin(t) * R * 1.03, form(t, v), np.cos(t) * R], -1) @ o.A.T * o.gr + o.c)(u * TAU + np.pi, R0 * .96 + br * v); up = o.A[:, 1]; w.teil(flaeche(f, 84, 12, 'samt', '#ffffff', dick=.013, minu=44, minv=5, streu=.02), kn, lambda P, N, C: C * np.where((N @ up)[:, None] > 0, lin(c), farbl(innen or p['B'], .95)), rund=False); u = np.linspace(0, 1, 97)[:-1]; w.teil(rohr(f(u, 0 * u + 1), r, 7 / S.q, 'seil', rand or p['MH'], geschlossen=True), kn); return f
def hutband(w, o, R, y, h, c=None, kn='Head', schnalle=True): p = w.p; w.teil(o.m(dreh([(R + .006, y), (R + .014, y + .010), (R + .014, y + h - .010), (R + .004, y + h)], 52, 'samt', c or p['B'], laengs=False)), kn); [w.teil(rohr([o.v(np.sin(a) * (R + .013), y + q, np.cos(a) * (R + .013)) for a in np.linspace(0, TAU, 49)[:-1]], .0055, 6 / S.q, 'metall', p['M'], geschlossen=True), kn) for q in (.004, h - .004)]; schnalle and w.edel(kn, o.v(0, y + h / 2, R + .020), o.A[:, 2], o.A[:, 1], .030, .040, .016)
def zylinder(w, hoch=.40, R=.190, c=None, kipp=-10, y=.135, weit=1.10, br=.135, band=None):
    p = w.p; c = c or p['A']; o = huttop(w, y, kipp); w.teil(o.m(dreh(spline([(R * 1.04, .0), (R * .98, hoch * .35), (R * weit, hoch * .92), (R * weit * .97, hoch), (R * weit * .90, hoch * 1.01), (0, hoch * 1.0)], 4), 56, 'samt', c, laengs=False)), 'Head', lambda P, N, C: C * (1 + .07 * S3.nz(P, 9, 3, 3))[:, None]); krempe(w, o, R * 1.04, br, lambda t, v: .055 * np.abs(np.sin(t)) ** 2 * v ** 1.6 - .014 * v, c); hutband(w, o, R * 1.01, .012, .070, band); w.teil(rohr([o.v(np.sin(a) * R * weit, hoch * .975, np.cos(a) * R * weit) for a in np.linspace(0, TAU, 57)[:-1]], .0075, 6 / S.q, 'metall', p['M'], geschlossen=True), 'Head'); return o
def dreispitz(w, c=None, y=.120, kipp=-8, R=.222, federn=True, emblem=True):
    p = w.p; c = c or p['A']; o = huttop(w, y, kipp); w.teil(o.m(dreh(spline([(R * 1.02, -.01), (R * .98, .07), (R * .78, .155), (R * .40, .195), (0, .205)], 4), 52, 'samt', c, laengs=False)), 'Head'); f = krempe(w, o, R, .20, lambda t, v: (.030 + .215 * (.5 - .5 * np.cos(3 * (t))) ** .8) * v ** .85 * 1.0 if 0 else (.215 * np.clip(.5 - .5 * np.cos(3 * t + np.pi), 0, 1) ** .7 + .01) * v ** .9, c, p['B'], .011)
    if emblem: g = w.g('schaedel', 'knochen', anteil=.4, vox=.0065, k=.008, amp=.5, mass=.3); schaedel(w, g, 'Head', Ort(o.v(0, .135, R + .150), o.d(0, -.12, 1), o.d(0, 1, 0), .105)); [w.teil(rohr([o.v(s * .100, .075, R + .105), o.v(-s * .100, .185, R + .165)], .011, 8, 'knochen', '#f4ead4'), 'Head') for s in (1, -1)]
    if federn: federbusch(w, o.v(-.20, .10, .06), (-.55, .85, -.35), .46, 3)
    return o
def federbusch(w, q, d, l, n=3, farben=None, kn='Head', haeng=.42): p = w.p; F = farben or ((p['B'], p['L']), (p['M'], p['MH']), (p['A'], '#ffffff')); [w.teil(blatt3(a3(q), norm(a3(d)) + V3(.18 * (i - (n - 1) / 2), -.10 * i, -.12 * i), (0, .3, 1), l * (1 - .13 * i), .115, *F[i % 3], 'lanze', 10, .18, haeng, .03, 'halm', zick=.10), kn, rund=False) for i in range(n)]
def turban(w, c=None, c1=None, y=.115, lagen=5):
    p = w.p; H = w.H; c, c1 = c or p['A'], c1 or p['L']; g = w.g('turban', 'stoff', anteil=1.1, vox=.0095, k=.010, amp=1.1); g.ei('Head', H(0, y + .055, -.030), (.200, .190, .200), c, None, .02)
    for i in range(lagen): R = .232 - .020 * i; g.kette('Head', [(*kopfp(w, np.sin(a) * R, y + .038 * i + .055 * np.cos(a + (.9 if i % 2 else -.9)) * (1 if i < 4 else .3), np.cos(a) * R - .02), .050 - .004 * i) for a in np.linspace(0, TAU, 21)], c if i % 2 else c1, k=.008)
    g.ei('Head', H(0, y + .235, -.03), (.055, .050, .055), c1, None, .02); q = kopfp(w, 0, y + .075, .262); w.tab('Head', q - V3(0, 0, .010), (0, .25, 1), .072, .012, 8); w.edel('Head', q, (0, .25, 1), (0, 1, 0), .034, .046, .022); federbusch(w, q + V3(0, .05, -.02), (.05, 1, -.25), .34, 3, haeng=.30); q = kopfp(w, .20, y - .03, -.10); w.knochen('Haar1', 'Head', q, (110, 7, .8)); w.knochen('Haar2', 'Haar1', q + V3(.05, -.24, -.05), (90, 6, .8)); w.spitze['Haar2'] = V3(.02, -.26, -.02)
    bahn(w, lambda u, v: np.stack([q[0] + .02 + .07 * u + (v - .5) * (.09 + .08 * u) * .4, q[1] - .52 * u, q[2] - .02 - .06 * u + (v - .5) * (.10 + .10 * u) - .02 * np.sin(u * 7)], -1), lambda u, v: {'Head': np.clip(1 - u / .1, 0, 1), 'Haar1': np.clip(u / .1, 0, 1) * np.clip(1 - (u - .42) / .2, 0, 1), 'Haar2': np.clip((u - .42) / .2, 0, 1)}, c1, .10, 16, 8, .010, r=.005, innen=c)
def pilzhut(w, R=.42, c=None, punkte='#fff6e4', y=.10, kipp=-8, hoch=.27, lam='#f4e0c8', n=17, kn='Head', o=None, hell=.5):
    p = w.p; c = c or p['A']; o = o or huttop(w, y, kipp); k = R / .42; prof = spline([(0, hoch), (R * .42, hoch * .93), (R * .80, hoch * .60), (R * 1.0, hoch * .10), (R * .985, -.035 * k), (R * .90, -.030 * k)], 4); w.teil(o.m(dreh(prof[::-1], 60, 'samt', '#ffffff', laengs=False)), kn, lambda P, N, C: C * rampe((farbe(c, 1.35), c, farbe(c, .62)), np.clip(1 - ((P - o.c) @ o.A[:, 1]) / o.gr / hoch, 0, 1)) * (1 + .08 * S3.nz(P, 9, 3, 3))[:, None]); w.teil(o.m(dreh(spline([(R * .92, -.030 * k), (R * .60, .035 * k), (R * .34, .045 * k)], 4), 60, 'papier', '#ffffff', laengs=False)), kn, lambda P, N, C: C * lin(lam) * (.70 + .36 * np.cos(np.arctan2(*(((P - o.c) @ o.A)[:, [0, 2]].T)) * 44))[:, None], lambda P, N, C: lin(p['G']) * (hell * (.55 + .45 * np.cos(np.arctan2(*(((P - o.c) @ o.A)[:, [0, 2]].T)) * 44)))[:, None])
    r = np.random.default_rng(7)
    for i in range(n): a = i * 2.4; t = np.sqrt((i + .4) / n) * .93; j = int(t * (len(prof) * .62)); q = prof[min(j, len(prof) - 2)]; e = V3(np.sin(a), 0, np.cos(a)); f = o.v(*(e * q[0] + V3(0, q[1], 0))); s_ = (.026 + .022 * r.random()) * k * (1.2 - .5 * t); w.teil(kugelteil((0, 0, 0), (s_, s_ * .42, s_), punkte, 12).mat(basis(o.d(*(e * (q[0] / R) + V3(0, 1.1 - q[0] / R, 0))))).t(*f), kn, None, leucht(w, .45))
    return o
def taucherhelm(w, R=.345, c=None):
    p = w.p; c = c or p['M']; H = w.H; o = Ort(kopfp(w, 0, .010, .0), (0, 0, 1), (0, 1, 0), 1.0); g = w.g('helm', 'metall', anteil=1.1, vox=.009, k=.004, amp=1.2, mass=.8, saum=.02); g.ei('Head', o.c, (R, R * 1.02, R), c); g.ei('Head', o.c, (R - .035,) * 3, c, None, .003, 1); g.kette('Head', [o.p(0, .005, .15, .235), o.p(0, .005, .60, .262)], c, op=1, k=.006); g.quader('Head', o.v(0, -R - .10, .05), (.6, .20, .6), .01, c, None, .006, 1)
    w.teil(reif(o.v(0, .005, .245), (0, 0, 1), .238, .060, .020, p['MH'], 44, vorn=(0, 1, 0)), 'Head'); [w.teil(kugelteil(o.v(*(ei_(a) * .262 + V3(0, .005, .262))), .014, p['MH'], 9, 'metall'), 'Head') for a in np.arange(12) * TAU / 12]; w.teil(reif(o.v(0, -.225, .0), (0, 1, 0), .275, .070, .024, p['M'], 48), 'Head')
    for s in (1, -1): q = o.v(s * R * .93, .05, -.02); w.teil(reif(q, (s, .1, 0), .085, .050, .016, p['MH'], 26, vorn=(0, 1, 0)), 'Head'); w.teil(kugelteil(q + V3(s * .010, 0, 0), (.024, .080, .080), '#ffffff', 16), 'Head', glas(w, q, .080), leucht(w, .8)); [w.teil(rohr([q + V3(s * .045, cos(a) * .078, sin(a) * .078), q + V3(s * .045, -cos(a) * .078, -sin(a) * .078)], .0075, 6, 'metall', p['M']), 'Head') for a in (.8, 2.37)]
    q = o.v(0, R * .98, -.02); w.teil(dreh(spline([(0, .16), (.050, .155), (.052, .12), (.030, .10), (.032, .04), (.070, .015), (.078, -.02)], 3)[::-1], 22, 'metall', p['MH']).t(*q), 'Head'); scheibe(w, 'Head', o.v(0, R * .80, R * .62), (0, .8, .65), .062); [w.zier(spline(a3([o.v(s * .10, -.20, -.30), o.v(s * .26, -.02, -.44), o.v(s * .24, -.34, -.46), o.v(s * .16, -.56, -.34)]), 5), .030, 'Head', '#3a3a4c', stoff='leder') for s in (1, -1)]
def fluegelhelm(w, c='#c8d0e4', gr=1.0, nase=True):
    p = w.p; M_ = kopfp(w, 0, .055, -.012); w.teil(dreh(spline([(.256, .035), (.264, .070), (.254, .120), (.216, .195), (.140, .252), (.050, .290), (0, .330)], 3), 48, 'eisen', c).t(*M_), 'Head', lambda P, N, C: C * (1 + .12 * np.sign(np.sin(np.arctan2(P[:, 0], P[:, 2]) * 8)))[:, None]); w.teil(reif(M_ + V3(0, .062, 0), (0, 1, 0), .264, .055, .018, p['M'], 48), 'Head'); [w.zier([M_ + V3(np.sin(a) * R, y, np.cos(a) * R) for R, y in ((.264, .09), (.228, .186), (.150, .256), (.02, .332))], .013, 'Head', p['M']) for a in D2((0, 90, 180, 270))]; w.teil(dorn(M_ + V3(0, .30, 0), M_ + V3(0, .46, -.02), .030, p['M'], p['MH'], n=8, seg=4, stoff='metall'), 'Head')
    if nase: w.teil(blatt3(M_ + V3(0, .085, .262), (0, -1, .10), (0, .1, 1), .165, .070, p['M'], p['MH'], 'lanze', 6, .3, 0, .08, 'metall'), 'Head', rund=False)
    w.edel('Head', M_ + V3(0, .115, .268), (0, .35, 1), (0, 1, 0), .032, .046, .020)
    for s in (1, -1):
        for L_ in range(2):
            for j in range(6): a = D2(8 + 15 * j); l = (.44 - .040 * j) * gr * (1 if L_ == 0 else .55); w.teil(blatt3(M_ + V3(s * (.262 + .012 * L_), .085 - .012 * j, .02 - .012 * j), (s * np.sin(a) * .72, np.cos(a), -.45), (s * .75, .1, .6), l, .085 * gr, p['MH'] if L_ else '#ffffff', p['L'] if L_ == 0 else p['MH'], 'lanze', 7, .18, .14, .05, 'metall'), 'Head', rund=False)
        w.edel('Head', M_ + V3(s * .282, .070, .03), (s, .1, .3), (0, 1, 0), .028, .034, .018)
def kaiserhut(w, c=None, kipp=-6):
    """Kaiserkrone: Kappe, schwebende Platte, Perlenschnüre vorn und hinten."""
    p = w.p; c = c or p['D']; o = huttop(w, .125, kipp); w.teil(o.m(dreh(spline([(.232, -.01), (.236, .05), (.205, .14), (.180, .21), (0, .22)], 4), 48, 'samt', c, laengs=False)), 'Head'); hutband(w, o, .230, .0, .058, p['A']); w.teil(o.m(quader(.40, .026, .62, 'samt', .008, None, c), (0, .245, .0)), 'Head', rund=False); [w.teil(o.m(rohr([(-.20, .245, z), (.20, .245, z)], .016, 8, 'metall', p['M'])), 'Head') for z in (.31, -.31)]; [w.teil(o.m(rohr([(x, .245, -.31), (x, .245, .31)], .011, 8, 'metall', p['M'])), 'Head') for x in (.20, -.20)]; w.edel('Head', o.v(0, .10, .230), o.d(0, .2, 1), (0, 1, 0), .040, .055, .022)
    for z in (.315, -.315):
        for i in range(8): x = -.175 + .05 * i; q = o.v(x, .235, z); l = .165 if z > 0 else .27; kn = w.knochen(f'Schnur{i}{"v" if z > 0 else "h"}', 'Head', q, (80, 4.2, 1.1)); w.spitze[kn] = V3(0, -l, 0); [w.teil(kugelteil(q - V3(0, .020 + j * .0215, 0), .0098, p['GH'] if j % 3 == 2 else p['L'] if j % 3 else p['MH'], 7), kn, None, leucht(w, .8) if j % 3 == 2 else None) for j in range(int(l / .0215))]
    for s in (1, -1): q = o.v(s * .235, .02, .02); kn = w.knochen(f'Quast{s}', 'Head', q, (75, 4, 1.1)); w.spitze[kn] = V3(0, -.3, 0); w.teil(rohr([q, q + V3(s * .02, -.16, .03), q + V3(s * .015, -.34, .05)], .006, 5, 'seil', p['A']), kn); w.teil(dreh(spline([(0, .05), (.020, .04), (.026, .01), (.018, -.02), (.026, -.12), (0, -.12)], 3)[::-1], 12, 'seil', p['A']).t(*(q + V3(s * .015, -.36, .05))), kn); w.edel(kn, q + V3(s * .018, -.18, .045), (0, 0, 1), (0, 1, 0), .018, .024, .012)
def hasenkapuze(w, c=None, innen=None):
    """Flauschige Kapuze mit langen Hasenohren."""
    p = w.p; H = w.H; c, innen = c or '#fff6fa', innen or p['A']; k = w.g('kapuze', 'fell', anteil=1.0, vox=.010, k=.02, amp=1.6, mass=.7); k.ei('Head', H(0, .050, -.040), (.268, .262, .250), c, None, .04); k.kette('Head', [H(0, -.08, -.10, .215), H(0, -.20, -.09, .185)], c, k=.05); k.ei('Head', H(0, -.010, .150), (.205, .222, .235), c, None, .012, 1); k.ei('Head', H(0, .020, -.02), (.226, .228, .222), c, None, .008, 1); k.quader('Head', H(0, -.42, .05)[:3], (.4, .17, .4), .01, c, None, .01, 1)
    k.kette('Head', [(*kopfp(w, np.sin(a) * .232, -.005 + np.cos(a) * .244, .122 - .035 * np.cos(a) - .055 * abs(np.sin(a))), .034) for a in D2(np.linspace(-125, 125, 21))], '#ffffff', k=.02)
    for s in (1, -1):
        L = [kopfp(w, s * .11, .27, -.05), kopfp(w, s * .15, .44, -.06), kopfp(w, s * .19, .60, -.10), kopfp(w, s * .25, .70, -.02 if s > 0 else -.16)]; a = w.knochen(f'Hase{s}', 'Head', L[0], (190, 10, .2)); b = w.knochen(f'Hase{s}b', a, L[1], (120, 7, .5)); w.spitze[b] = L[3] - L[1]; k.kette([a, a, b], [(*q, r) for q, r in zip(L, (.052, .070, .062, .022))], c, sy=.45, k=.02, seite=(1, 0, 0)); w.teil(blatt3(L[0] + V3(0, .04, .030), L[2] - L[0], (0, 0, 1), .33, .085, innen, p['L'], 'oval', 7, .10, -.05, .03, 'bluete'), a, rund=False); w.teil(blatt3(L[1] + V3(0, .05, .030), L[3] - L[1], (0, 0, 1), .20, .080, innen, p['L'], 'oval', 6, .10, -.05, .03, 'bluete'), b, rund=False); schleife(w, a, L[0] + V3(s * .02, .02, .05), .07) if s > 0 else None
def schleife(w, kn, q, r, c=None):
    p = w.p; c = c or p['A']; q = a3(q); [w.teil(blatt3(q, (s * 1, .35, .05), (0, 0, 1), r * 1.6, r * 1.3, farbe(c, .8), c, 'keil', 6, .35, 0, .16, 'samt'), kn, rund=False) for s in (1, -1)]; [w.teil(blatt3(q, (s * .5, -1, .05), (0, 0, 1), r * 1.8, r * .7, c, farbe(c, 1.3), 'keil', 6, .2, .1, .08, 'samt'), kn, rund=False) for s in (1, -1)]; w.edel(kn, q + V3(0, 0, r * .25), (0, 0, 1), (0, 1, 0), r * .26, r * .30, r * .16)
def maske_fuchs(w, kn, o):
    p = w.p; g = w.g('maske', 'glatt', anteil=.7, vox=.0075, k=.010, amp=.3); o.ei(g, kn, (0, 0, 0), (.42, .42, .16), '#fffaf4', k=.06); o.kette(g, kn, [(0, -.10, .08, .20), (0, -.22, .30, .10)], '#fffaf4', k=.08); [o.kette(g, kn, [(s * .24, .25, 0, .14), (s * .36, .66, .0, .02)], '#fffaf4', sy=.5, k=.05) for s in (1, -1)]; q = o.c; A = o.A; gr = o.gr
    def mal(P, C, N, g_): l = (P - q) @ A / gr; x, y, z = l.T; a = np.abs(x); C = misch(C, p['A'], maske(np.abs(y - .06 - .5 * (a - .17)), .050, .035) * maske(np.abs(a - .18), .13, .11)); C = misch(C, p['A'], maske(np.hypot(a - .33, y - .50) , .13, .09)); C = misch(C, p['A'], maske(np.abs(y + .12 + .25 * a), .022, .012) * maske(a, .16, .19) * maske(a, .38, .34)); C = misch(C, p['M'], maske(np.hypot(x, y - .24) , .075, .055)); return misch(C, '#2a1018', maske(np.hypot(x, (y + .22)) , .055, .035) * maske(z, .30, .36))
    g.malen.append(mal)


# ------------------------------------------------------------------ Schultern und Rüstung
def platten(w, n=3, R=.165, c=None, stachel=False, edel=True, rand=None, hebt=0.0, muster=None, stoff='metall', glut=None):
    """Schulterplatten in Lagen mit Goldrand."""
    p = w.p; b = w.breit; sy = w.P['Arm1'][1]; c = c or p['A']
    for s in (1, -1):
        for j in range(n)[::-1]:
            q = V3(s * (.255 + .060 * j) * b, sy + .055 + hebt - .055 * j, 0); d = norm(V3(s * (.50 + .30 * j), 1 - .20 * j, 0)); r = R * (1 - .06 * j) * b; h = r * .52; o = Ort(q, (0, 0, 1), d, 1.0); kn = lambda P, s=s, j=j: {'Body': 0 * P[:, 0] + (.62, .38, .20)[min(j, 2)], f'Arm{s}': 0 * P[:, 0] + (.38, .62, .80)[min(j, 2)]}
            w.teil(o.m(dreh(spline([(r * 1.02, -.012), (r, .0), (r * .90, h * .42), (r * .58, h * .82), (0, h)], 4), 34, stoff, '#ffffff', laengs=False).s_(1, 1, 1.16)), kn, lambda P, N, C, o=o, r=r: (lambda l: misch(misch(C * lin(c) * (1 + .10 * S3.nz(P, 12, 3, 3))[:, None], p['M'], maske(np.abs(np.hypot(l[:, 0], l[:, 2] / 1.16) / r - .74), .040, .025)), p['MH'], _motiv(muster or w.mu, l[:, 0] * 1.0, l[:, 2], .040)))((P - o.c) @ o.A), glut); w.teil(rohr([o.v(np.sin(a) * r * 1.02, -.006, np.cos(a) * r * 1.02 * 1.16) for a in np.linspace(0, TAU, 41)[:-1]], .0105, 7 / S.q, 'metall', rand or p['MH'], geschlossen=True), kn)
            if j == 0 and edel: w.edel('Body' if 0 else f'Arm{s}', o.v(0, h + .004, 0), d, (0, 0, 1), .030, .044, .020)
            if stachel: [w.teil(dorn(o.v(np.sin(a) * r * .55, h * .72, np.cos(a) * r * .6), o.v(np.sin(a) * r * .95, h * .8 + (stachel if stachel is not True else .13) * (1.2 if i == 1 else .85), np.cos(a) * r * 1.1), .026, p['M'], p['MH'], n=7, seg=4, stoff='metall'), f'Arm{s}') for i, a in enumerate(D2((s * 90 - 55, s * 90, s * 90 + 55)))] if j < 2 else None
def schulterfedern(w, F, F2, l=.22, lagen=3, n=9, stoff='halm', form='lanze', auf=0.0, br=.085, glut=0):
    """Mantel aus Federn, Blättern oder Schuppen über den Schultern."""
    F2 = F2 if isinstance(F2, (list, tuple)) else [F2]
    for s in (1, -1):
        for L_ in range(lagen):
            for j in range(n): a = D2(4 + 176 * j / (n - 1) + 8 * (L_ % 2)); q = V3(s * (.150 + (.105 + .022 * (lagen - 1 - L_)) * np.sin(a)) * w.breit, w.P['Arm1'][1] + .100 - .036 * (lagen - 1 - L_), (.125 + .012 * (lagen - 1 - L_)) * np.cos(a)); w.teil(blatt3(q, (s * np.sin(a) * 1.0, -.30 + .24 * L_ + auf, np.cos(a) * .85), (s * .4, 1, .3), l * (1 - .08 * L_), br, F, F2[(j + L_) % len(F2)], form, 7, .22, .50, .05, stoff, zick=.07 if stoff == 'halm' else 0), lambda P: _schulter(w, P), None, (lambda P, N, C: C * glut) if glut else None, rund=False)
def schulterkristalle(w, n=6, l=.24, c0=None, c1=None, je=.5):
    p = w.p; r = np.random.default_rng(3)
    for s in (1, -1):
        for i in range(n): a = D2(-55 + 110 * i / (n - 1)); q = V3(s * (.27 + .05 * np.cos(a)) * w.breit, w.P['Arm1'][1] + .055, .14 * np.sin(a)); d = norm(V3(s * (.45 + .5 * r.random()), 1, 1.0 * np.sin(a))); w.teil(kris(q - d * .02, q + d * l * (.65 + .5 * np.cos(a * 1.3) * r.uniform(.8, 1.1)), .034, 6, c0 or p['G'], c1 or '#ffffff', .5, .6), f'Arm{s}', None, leucht(w, je), rund=False)
def schulterdrachen(w, gr=.21, c0=None, c1=None, bauen=drachenkopf):
    p = w.p; g = w.g('schulterkopf', 'schuppen', anteil=1.1, vox=.0085, k=.012, amp=.7, mass=.4)
    for s in (1, -1): bauen(w, g, f'Arm{s}', Ort((s * .315 * w.breit, w.P['Arm1'][1] + .080, .03), (s * .62, .10, .78), (0, 1, 0), gr), c0 or p['A'], c1 or p['L'])
def schulterschaedel(w, gr=.19, c='#f4ead4', hoerner=True):
    p = w.p; g = w.g('schulterkopf', 'knochen', anteil=1.0, vox=.008, k=.010, amp=.6, mass=.4)
    for s in (1, -1):
        o = Ort((s * .315 * w.breit, w.P['Arm1'][1] + .085, .03), (s * .55, .05, .85), (0, 1, 0), gr); schaedel(w, g, f'Arm{s}', o, c, kiefer=False)
        if hoerner: [w.teil(rohr(spline(a3([o.v(t * .30, .30, -.05), o.v(t * .70, .55, -.10), o.v(t * .72, .98, .10)]), 5), lambda x: .13 * gr * (1 - x) ** .7 + .002, 8 / S.q, 'knochen', p['M']), f'Arm{s}') for t in (1, -1)]
def schulterfels(w, c='#2a2230', risse=1.0, spitz=True, R=.13):
    """Schultern aus Gestein, aus den Rissen glüht es."""
    p = w.p; r = np.random.default_rng(5)
    for s in (1, -1):
        g = w.g(f'fels{s}', 'stein', anteil=.7, vox=.010, k=.012, amp=1.5, mass=.7)
        for i in range(9): g.quader(f'Arm{s}', (s * (.205 + .175 * r.uniform(0, 1)) * w.breit, w.P['Arm1'][1] + .085 - .05 * (i % 3 == 2) + .035 * r.uniform(-1, 1), .13 * r.uniform(-1, 1)), tuple(R * r.uniform(.38, .62, 3)), .012, c, tuple(r.uniform(-45, 45, 3)), .015)
        z = lambda P: (lambda q: maske(q[:, 1] - q[:, 0], .10, .02))(S3.zellen(P, 9, 4)); g.malen.append(lambda P, C, N, g_: misch(C, p['G'], risse * z(P))); g.glut = lambda P, C, N, g=None: (lin(p['G']) * z(P)[:, None] + lin(p['GH']) * .4 * (z(P) ** 3)[:, None]) * risse
        if spitz: [w.teil(kris((s * (.30 + .05 * j) * w.breit, w.P['Arm1'][1] + .10, -.07 + .07 * j), (s * (.36 + .13 * j) * w.breit, w.P['Arm1'][1] + .34 - .06 * j, -.13 + .11 * j), .042, 5, c, farbe(c, 3), .4, .8), f'Arm{s}', rund=False) for j in range(3)]
def schulterrosen(w, gr=1.0, bauen=None, n=3):
    for s in (1, -1): [(bauen or rose)(w, f'Arm{s}', V3(s * (.27 + .055 * (i % 2)) * w.breit, w.P['Arm1'][1] + .10 + .02 * (i == 1), .11 - .11 * i), (s * .55, 1, .45 - .45 * i), (.105 if i == 1 else .085) * gr) for i in range(n)]
def rose(w, kn, c, d, r, c0=None, c1=None, blaetter=True):
    """Gefüllte Rose."""
    p = w.p; c0, c1 = c0 or farbe(p['A'], .55), c1 or p['A']; o = Ort(c, (0, 0, 1) if abs(norm(a3(d))[1]) > .3 else (0, 1, .01), d, r)
    for L_, (n, k, h, a_) in enumerate(((5, 1.0, .0, 1.0), (5, .82, .12, .62), (4, .62, .22, .34), (3, .40, .30, .14))): [w.teil(blatt3(o.v(*(V3(np.sin(a), 0, np.cos(a)) * .10 * k + V3(0, h, 0))), o.d(np.sin(a) * a_, 1.05 - a_ * .75, np.cos(a) * a_), o.d(-np.sin(a), a_, -np.cos(a)), r * 1.0 * (.6 + .4 * k), r * 1.05 * k, c0, c1 if L_ < 2 else farbe(c1, 1.25), 'oval', 6, -.30, -.18, .05, 'bluete'), kn, rund=False) for a in (np.arange(n) + .37 * L_) * TAU / n]
    if blaetter: [w.teil(blatt3(o.v(0, -.05, 0), o.d(np.sin(a), .05, np.cos(a)), o.d(0, 1, 0), r * 1.35, r * .75, '#1f5a34', '#6ab84a', 'spitz', 6, .25, .3, .05), kn, rund=False) for a in (np.arange(3) + .2) * TAU / 3]
def lotus(w, kn, c, d, r, c0=None, c1=None, blaetter=False, glut=.35):
    p = w.p; c0, c1 = c0 or p['A'], c1 or p['L']; o = Ort(c, (0, 0, 1) if abs(norm(a3(d))[1]) > .3 else (0, 1, .01), d, r)
    for L_, (n, a_, k) in enumerate(((8, 1.1, 1.0), (8, .70, .88), (6, .32, .70))): [w.teil(blatt3(o.c, o.d(np.sin(a) * a_, 1.0 - .55 * a_, np.cos(a) * a_), o.d(-np.sin(a), a_, -np.cos(a)), r * 1.15 * k, r * .52, c0, c1, 'oval', 6, .28, -.30, .04, 'weiss'), kn, None, lambda P, N, C: C * glut, rund=False) for a in (np.arange(n) + .5 * (L_ % 2)) * TAU / n]
    w.teil(kugelteil(o.v(0, .30, 0), r * .17, p['GH'], 10), kn, None, leucht(w))
def kirschbluete(w, kn, c, d, r, c0='#ff9ac0', c1='#fff0f6'): o = Ort(c, (0, 0, 1) if abs(norm(a3(d))[1]) > .5 else (0, 1, .01), d, r); [w.teil(blatt3(o.c, o.d(np.sin(a), .28, np.cos(a)), o.d(0, 1, 0), r, r * .85, c1, c0, 'keil', 5, .10, -.15, .05, 'weiss'), kn, rund=False) for a in np.arange(5) * TAU / 5]; w.teil(kugelteil(o.v(0, .14, 0), r * .20, w.p['GH'], 8), kn, None, leucht(w, .7))
def brustplatte(w, c=None, rand=None, runen=True, tief=.02, edel=True):
    """Brustharnisch über der Robe."""
    p = w.p; b = w.breit; c = c or p['A']; hy, sy = w.P['Body'][1], w.P['Arm1'][1]; T = sy - hy; g = w.g('panzer', 'metall', anteil=1.0, vox=.010, k=.03, amp=1.2, mass=.9); g.kette('Body', [(0, hy + T * .14, .010, (.168 + .02) * b), (0, hy + T * .42, .018, (.184 + .02) * b), (0, hy + T * .74, .022, (.200 + .02) * b), (0, sy - .02, .004, (.180 + .02) * b)], c, sx=1.16, sy=.92, k=.05); [g.ei('Body', (s * .085 * b, hy + T * .72, .125), (.095 * b, .085 * b, .070), c, None, .04) for s in (1, -1)]
    [g.kette('Body', [(s * .30 * b, sy - .05, 0, .125 * b), (s * .50 * b, sy - .12, 0, .13 * b)], c, op=1, k=.012) for s in (1, -1)]; g.quader('Body', (0, hy - .13, 0), (.6, .19, .6), .01, c, None, .010, 1); g.quader('Body', (0, sy + .30, 0), (.6, .22, .6), .01, c, None, .012, 1)
    def mal(P, C, N, g_): x, y, z = P.T; a = np.abs(x); u = y - hy - T * .12; C = misch(C, rand or p['M'], maske(np.abs(a - .014 - .10 * np.abs(y - hy - T * .5)), .010, .006) * maske(z, .02, .06)); C = misch(C, rand or p['M'], maske(np.abs(y - hy - T * .42 - .20 * a), .009, .005) * maske(z, -.05, 0)); return misch(C, p['MH'], .9 * runen * _motiv(w.mu, a - .105 * b, y - hy - T * .66, .045) * maske(z, .05, .09))
    g.malen.append(mal); g.glut = (lambda P, N, C, g=None: lin(p['G']) * (.8 * maske(np.abs(np.abs(P[:, 0]) - .014 - .10 * np.abs(P[:, 1] - hy - T * .5)), .0055, .002) * maske(P[:, 2], .02, .06))[:, None]) if runen else None
    if getattr(w, 'mantel', 'mantel') is None:   # Halsberge schließt den Harnisch nach oben
        w.teil(dreh(spline([(.236 * b, -.035), (.232 * b, .005), (.190 * b, .040), (.142 * b, .066), (.128 * b, .100), (.140 * b, .125)], 4), 52, 'metall', c, laengs=False).s_(1.10, 1, .92).t(0, sy + .035, .006), 'Body', lambda P, N, C: C * (.92 + .10 * np.sign(np.sin((P[:, 1] - sy) * 120)))[:, None]); [w.teil(rohr([(np.sin(a) * r * b * 1.10, sy + .035 + y, .006 + np.cos(a) * r * b * .92) for a in np.linspace(0, TAU, 57)[:-1]], .0085, 7 / S.q, 'metall', rand or p['MH'], geschlossen=True), 'Body') for r, y in ((.238, -.032), (.142, .124))]; [w.edel('Body', (np.sin(a) * .215 * b * 1.10, sy + .062, .006 + np.cos(a) * .215 * b * .92), (np.sin(a), .8, np.cos(a)), (0, 1, 0), .016, .022, .010) for a in np.arange(8) * TAU / 8 + .39]
    if edel: w.edel('Body', (0, hy + T * .62, .245 * b), (0, .1, 1), (0, 1, 0), .046, .066, .026); w.tab('Body', (0, hy + T * .62, .232 * b), (0, .1, 1), .112, .010, 8, rand or p['MH'])
def armschienen(w, c=None, stachel=False, flosse_=False):
    p = w.p; b = w.breit; c = c or p['A']
    for s in (1, -1):
        e = w.P[f'Elbow{s}']; h = w.handR if s < 0 else w.handL; ax = norm(h - e); q = e * .30 + h * .70; o = Ort(q, (0, 0, 1), -ax); l = np.linalg.norm(h - e); R = .124 * b * getattr(w, 'aer', 1.0); w.teil(o.m(dreh(spline([(R * 1.06, -.075), (R * 1.03, -.060), (R * .98, .02), (R * .96, .085), (R * 1.04, .105)], 4), 34, 'metall', '#ffffff', laengs=False)), f'Elbow{s}', lambda P, N, C, o=o: (lambda l_: misch(C * lin(c), p['M'], np.clip(maske(np.abs(l_[:, 1] - .012), .010, .006) + maske(np.abs(np.abs(np.sin(np.arctan2(l_[:, 0], l_[:, 2]) * 3))), .12, .06), 0, 1)))((P - o.c) @ o.A)); [w.teil(rohr([o.v(np.sin(a) * r, y, np.cos(a) * r) for a in np.linspace(0, TAU, 37)[:-1]], .010, 7 / S.q, 'metall', p['MH'], geschlossen=True), f'Elbow{s}') for y, r in ((-.074, R * 1.06), (.105, R * 1.04))]
        aus = norm(V3(s, .1, .25) - ax * (V3(s, .1, .25) @ ax)); w.edel(f'Elbow{s}', q + aus * R * 1.0, aus, -ax, .026, .040, .018)
        if stachel: [w.teil(dorn(o.v(0, y, 0) + aus * R * .9, o.v(0, y + .05, 0) + aus * (R + .12), .022, p['M'], p['MH'], n=6, seg=4, stoff='metall'), f'Elbow{s}') for y in (.00, .05)]
def beinschienen(w, c=None, stachel=False):
    p = w.p; b = w.breit; c = c or p['A']
    for s in (1, -1): kn, f = w.P[f'Knee{s}'], w.P[f'Foot{s}']; o = Ort(kn * .45 + f * .55, (0, 0, 1), kn - f); w.teil(o.m(dreh(spline([(.094 * b, -.075), (.088 * b, .0), (.102 * b, .085), (.112 * b, .105)], 4), 30, 'metall', c, laengs=False)), f'Knee{s}'); w.teil(kugelteil(kn * .86 + f * .14 + V3(0, 0, .070 * b), (.062 * b, .070 * b, .050 * b), p['M'], 16, 'metall'), f'Knee{s}'); w.edel(f'Knee{s}', kn * .86 + f * .14 + V3(0, 0, .118 * b), (0, 0, 1), (0, 1, 0), .020, .030, .014); stachel and w.teil(dorn(kn * .9 + f * .1 + V3(0, .02, .10 * b), kn + V3(0, .14, .14 * b), .022, p['M'], p['MH'], n=6, seg=4, stoff='metall'), f'Knee{s}')
def fellkragen(w, c='#f4f4fc', c1='#d8dcf0', R=1.0, n=20, l=1.0): pelzkragen(w, c, c1, R, l)
def hochkragen(w, c=None, innen=None, hoch=.42, weit=.36):
    """Hoher Vampirkragen hinter dem Kopf."""
    p = w.p; c, innen = c or p['D'], innen or p['A']; yk = w.P['Arm1'][1] + .06
    def fo(u, v): a = D2(-128 + 256 * v); q = np.abs(v * 2 - 1); R = .150 + (weit - .150) * u ** .8; h = hoch * (1 - .50 * q ** 2.0 + .10 * np.cos(v * TAU * 3)) * u; return np.stack([np.sin(a) * R * 1.02, yk + h, -np.cos(a) * R * .92 - .02], -1)
    bahn(w, fo, lambda u, v: {'Body': 1 + 0 * u}, c, .06, 12, 40, .012, innen=innen, r=.008, muster=lambda u, v, C, P: misch(C, p['M'], _motiv(w.mu, (v * 9 % 1 - .5) * .10, (u - .55) * hoch * .8, .034)))
def rosetten(w, n=8, y=None, kn='Body'): [w.edel(kn, (np.sin(a) * .285 * w.breit, (y or w.gy - .05), np.cos(a) * .250 * w.breit), (np.sin(a), 0, np.cos(a)), (0, 1, 0), .018, .028, .012) for a in np.arange(n) * TAU / n]


# ------------------------------------------------------------------ Stabköpfe
def stab(w, oben=.80, unten=.84, c='#4a2a26', stoff='eiche', **k):
    s, ax, q = schaft(w, oben=oben, unten=unten, c=c, stoff=stoff, **k); return s, ax, Ort(s, np.cross(norm(np.cross(ax, V3(0, 0, 1))), ax), ax)
def kelch(w, o, r=.040): p = w.p; w.teil(o.m(dreh(spline([(.0, -.02), (r * .72, -.01), (r * 1.1, .03), (r * .78, .06), (.0, .07)], 3)[::-1], 14, 'metall', p['M'])), 'Staff')
def stab_kralle(w, n=4, l=.30, r=.032, weit=.10, kugel_=.075, c1=None, **k):
    """Drachenklaue umschließt eine glühende Kugel."""
    p = w.p; s, ax, o = stab(w, **k); c = krallenstab(w, s, ax, n, p['D'], c1 or p['M'], l, r, weit, 'metall'); w.knochen('Stern', 'Staff', c); w.teil(kugelteil(c, kugel_, '#ffffff', 24), 'Stern', glas(w, c, kugel_), leucht(w, .8)); return c, o
def stab_planet(w, r=.085, **k): s, ax, o = stab(w, **k); p = w.p; kelch(w, o); c = o.v(0, .20, 0); w.knochen('Stern', 'Staff', c); planet(w, 'Stern', c, r, 0, True); [w.teil(rohr(spline(a3([o.v(0, .05, 0), o.v(t * .13, .10, 0), o.v(t * .155, .22, 0), o.v(t * .10, .33, 0)]), 5), lambda x: .014 * (1 - .6 * x), 8, 'metall', p['M']), 'Staff') for t in (1, -1)]; [w.teil(_stern3(.030, .012, 5, p['GH']).mat(o.A * [1, 1, z]).t(*o.v(t * .10, .345, 0)), 'Staff', None, leucht(w), rund=False) for t in (1, -1) for z in (1, -1)]; return c, o
def stab_uhr(w, **k):
    p = w.p; s, ax, o = stab(w, **k); kelch(w, o); c = o.v(0, .185, 0); w.teil(o.m(reif((0, .185, 0), (0, 0, 1), .118, .044, .016, p['M'], 40, vorn=(0, 1, 0))), 'Staff'); w.teil(o.m(kugelteil((0, .185, 0), (.112, .112, .012), p['GH'], 26)), 'Staff', None, leucht(w, .45)); [w.teil(o.m(platte(raute2d(.006, .013), .010, .002, 'metall', p['M']).t(*(ei_(i * TAU / 12) * .092 + V3(0, .185, .012 * z)))), 'Staff', rund=False) for i in range(12) for z in (1, -1)]
    for nm, l, je in (('Stabzeiger1', .055, .10), ('Stabzeiger2', .085, .8)): kn = w.knochen(nm, 'Staff', c); [w.teil(blatt3(c + o.A[:, 2] * .018 * z, o.A[:, 1], o.A[:, 2], l, .018, p['D'], p['D'], 'lanze', 4, .2, 0, .06, 'metall'), kn, rund=False) for z in (1, -1)]; w.takt.append(lambda c_, kn=kn, je=je: _umachse(w, c_, kn, o.A[:, 2], -runden(w, c_, je)))
    zahnrad(w, w.knochen('Stern', 'Staff', o.v(.13, .06, 0)), o.v(.13, .06, 0), .055, tuple(o.A[:, 2]), 11, d=.018); w.teil(o.m(dorn((0, .30, 0), (0, .42, 0), .026, p['M'], p['MH'], n=8, seg=4, stoff='metall')), 'Staff'); return c, o
def stab_mond(w, r=.17, voll=False, f=None, **k): p = w.p; s, ax, o = stab(w, **k); kelch(w, o); c = o.v(0, .06 + r, 0); w.teil(o.m(platte(mond2d(r, .46, 30), .034, .010, 'metall', f or p['MH']).r(0, 0, -20), (0, .06 + r, 0)), 'Staff', None, lambda P, N, C: C * .12); w.knochen('Stern', 'Staff', c + o.A[:, 0] * r * .22); [w.teil(_stern3(r * .36, r * .14, 5, p['GH']).mat(o.A * [1, 1, z]).t(*(c + o.A[:, 0] * r * .22)), 'Stern', None, leucht(w), rund=False) for z in (1, -1)]; return c, o
def stab_schaedel(w, gr=.17, hoerner=True, **k):
    p = w.p; s, ax, o = stab(w, **k); g = w.g('stabkopf', 'knochen', anteil=.8, vox=.0075, k=.010, amp=.6, mass=.4); q = Ort(o.v(0, .13, 0), (0, 0, 1), ax, gr); kelch(w, o); schaedel(w, g, 'Staff', q)
    if hoerner: [w.teil(rohr(spline(a3([q.v(t * .32, .25, -.05), q.v(t * .85, .40, -.10), q.v(t * 1.0, .95, .0), q.v(t * .72, 1.25, .1)]), 5), lambda x: .15 * gr * (1 - x) ** .7 + .002, 9 / S.q, 'knochen', p['M']), 'Staff') for t in (1, -1)]
    w.knochen('Flamme', 'Staff', q.v(0, .48, 0)); flammen(w, q.v(0, .50, -.05), 'Flamme', .24, .06, 8, ax, 1); return q.c, o
def stab_kopf(w, bauen, gr=.17, y=.14, art='schuppen', c0=None, c1=None, **k): p = w.p; s, ax, o = stab(w, **k); g = w.g('stabkopf', art, anteil=.9, vox=.0075, k=.010, amp=.6, mass=.4); g.kette('Staff', [(*o.v(0, -.04, 0), .032), (*o.v(0, y * .5, -.02), .034), (*o.v(0, y, -.02), .036)], c0 or p['A']); bauen(w, g, 'Staff', Ort(o.v(0, y, 0), (0, .05, 1), ax, gr), c0 or p['A'], c1 or p['L']); return o.v(0, y, 0), o
def stab_sense(w, l=.62, **k):
    """Sense mit gebogener Klinge, Schneide aus Licht."""
    p = w.p; s, ax, o = stab(w, **k); kelch(w, o); f = lambda u, v: (lambda a, b: o.c + np.stack([(-np.sin(a) * l * 1.0) * (1) , .06 + .26 * np.sin(a * 1.0) - .22 * a ** 2 + (v - .5) * 0, 0 * a], -1) @ o.A.T + (np.stack([0 * a, -(v) * b, 0 * a], -1) @ o.A.T))(u * 1.25, .155 * (1 - u) ** .75 + .006); m = flaeche(f, 30, 6, 'metall', '#ffffff', dick=.014, minu=20, minv=3); w.teil(m, 'Staff', lambda P, N, C: C * lin('#5a5468'), None, rund=False); u = np.linspace(0, 1, 31); w.teil(rohr(f(u, 0 * u + 1), .0075, 6, 'weiss', p['GH']), 'Staff', None, leucht(w)); w.teil(rohr(f(u, 0 * u), lambda t: .016 * (1 - .7 * t), 7, 'metall', p['M']), 'Staff'); w.edel('Staff', o.v(0, .05, .035), o.A[:, 2], ax, .034, .048, .022); w.teil(o.m(dorn((0, .08, 0), (.17, .17, 0), .026, p['M'], p['MH'], n=7, seg=4, stoff='metall')), 'Staff'); return o.v(0, .05, 0), o
def stab_blume(w, bauen=lotus, r=.13, **k): p = w.p; s, ax, o = stab(w, **k); bauen(w, 'Staff', o.v(0, .04, 0), ax, r); w.knochen('Stern', 'Staff', o.v(0, .20, 0)); w.teil(kugelteil(o.v(0, .20, 0), r * .30, '#ffffff', 16), 'Stern', glas(w, o.v(0, .20, 0), r * .30), leucht(w)); [w.teil(kugelteil(o.v(cos(a) * r * .75, .20 + .02 * sin(3 * a), sin(a) * r * .75), .011, p['GH'], 8), 'Stern', None, leucht(w)) for a in np.arange(6) * TAU / 6]; return o.v(0, .20, 0), o
def stab_korall(w, **k):
    p = w.p; s, ax, o = stab(w, **k); g = w.g('stabkopf', 'stein', anteil=.9, vox=.0075, k=.010, amp=.6, mass=.35); T = [(0, 0, 0, .030), (0, .14, 0, .024), (0, .34, 0, .009)]; o.kette(g, 'Staff', T, p['A'], k=.012)
    for t in (1, -1): o.kette(g, 'Staff', [(0, .06, 0, .022), (t * .09, .10, 0, .020), (t * .125, .20, 0, .015), (t * .115, .34, 0, .006)], p['A'], k=.012); o.kette(g, 'Staff', [(t * .11, .15, 0, .015), (t * .18, .21, .02, .011), (t * .20, .28, .02, .005)], p['L'], k=.010); o.kette(g, 'Staff', [(0, .20, 0, .015), (t * .05, .27, .03, .010), (t * .055, .33, .04, .005)], p['L'], k=.010)
    g.glut = lambda P, C, N, g=None: lin(p['G']) * (.5 * maske((P - s) @ ax, .20, .36))[:, None]; c = o.v(0, .12, .035); w.knochen('Stern', 'Staff', c); w.teil(kugelteil(c, .036, '#fff6ff', 18), 'Stern', None, leucht(w, .35)); return c, o
def stab_hammer(w, art='blitz', gr=1.0, **k):
    """Schwerer Hammer: blitz (Runenstahl), amboss (glühendes Metall), gott (Gold mit Flügeln), maschine (Kolben)."""
    p = w.p; s, ax, o = stab(w, r=.026, **{**dict(oben=.60, unten=.56), **k}); o.gr = gr; X = lambda m, *q: w.teil(o.m(m, q or (0, 0, 0)), 'Staff', rund=False); y = .10; w.knochen('Stern', 'Staff', o.v(0, .32, 0)); st = {'blitz': '#8a96b4', 'amboss': '#3a2a30', 'gott': p['MH'], 'maschine': '#6a6478'}[art]
    zf = lambda P, N, C: C * (1 + .10 * S3.nz(P, 14, 3, 3))[:, None]; ris = lambda P: (lambda q: maske(q[:, 1] - q[:, 0], .12, .03))(S3.zellen(P, 13, 4)); w.teil(o.m(quader(.36, .18, .17, 'eisen', .030, None, st), (0, y, 0)), 'Staff', zf if art != 'amboss' else lambda P, N, C: misch(C, p['G'], ris(P)), (lambda P, N, C: lin(p['G']) * ris(P)[:, None]) if art == 'amboss' else None, rund=False)
    for t in (1, -1): X(quader(.075, .235, .225, 'metall', .026, None, p['M'] if art != 'amboss' else '#4a3438'), t * .20, y, 0); X(quader(.030, .19, .18, 'eisen', .020, None, st), t * .250, y, 0); w.edel('Staff', o.v(0, y, .086 * t), o.A[:, 2] * t, ax, .045 * gr, .060 * gr, .022); [w.teil(o.m(platte(raute2d(.016, .030), .008, .002, 'weiss', p['GH']), (x, y, t * .088)), 'Staff', None, leucht(w), rund=False) for x in (-.11, .11)]
    X(dreh([(0, 0), (.052, 0), (.058, .014), (.040, .038), (0, .04)][::-1], 14, 'metall', p['M']), 0, y + .09, 0)
    if art == 'blitz': [w.teil(rohr(a3([o.v(t * .27, y + .06, 0), o.v(t * .33, y + .15, .03), o.v(t * .27, y + .19, -.02), o.v(t * .35, y + .31, .01)]), lambda x: .009 * (1 - .8 * x), 5, 'weiss', '#ffffff'), 'Stern', None, leucht(w, 1.0)) for t in (1, -1)]; w.teil(kris(o.v(0, y + .11, 0), o.v(0, y + .30, 0), .036, 6, p['G'], '#ffffff', .4, .7), 'Stern', None, leucht(w, .9), rund=False)
    if art == 'amboss': w.knochen('Flamme', 'Staff', o.v(0, y + .10, 0)); [flammen(w, o.v(x, y + .10, 0), 'Flamme', .16, .045, 5, ax, i) for i, x in enumerate((-.13, 0, .13))]
    if art == 'gott': [w.teil(blatt3(o.v(t * .05, y + .08, 0), o.d(t * np.sin(a), np.cos(a), -.1), o.A[:, 2], .30 - .035 * i, .065, p['MH'], '#ffffff', 'lanze', 6, .2, .1, .05, 'metall'), 'Staff', rund=False) for t in (1, -1) for i, a in enumerate(D2((12, 34, 56, 78)))]; w.teil(kris(o.v(0, y + .12, 0), o.v(0, y + .34, 0), .040, 6, p['G'], '#ffffff', .4, .7), 'Stern', None, leucht(w, .9), rund=False)
    if art == 'maschine': [X(dreh([(0, 0), (.026, 0), (.030, .10), (.040, .11), (.040, .14), (.030, .15), (0, .15)][::-1], 14, 'metall', p['M']), x, y + .08, z) for x in (-.10, .10) for z in (.04, -.04)]; w.teil(kugelteil(o.v(0, y + .15, 0), .050 * gr, '#ffffff', 16), 'Stern', glas(w, o.v(0, y + .15, 0), .050 * gr), leucht(w))
    return o.v(0, y, 0), o
def stab_laterne(w, art=0, **k): s, ax, o = stab(w, **{**dict(oben=.72), **k}); KM.laterne(w, s, ax); return s, o
def stab_besen(w, c='#e8c060', **k):
    p = w.p; s, ax, o = stab(w, **{**dict(oben=.62, unten=.70, krumm=.012, c='#6a4028', stoff='rinde'), **k}); r = np.random.default_rng(2); [w.teil(reif(o.v(0, y, 0), ax, .052 + .02 * i, .026, .010, p['A'], 18, stoff='seil'), 'Staff') for i, y in enumerate((.02, .07))]
    for i in range(46): a = i * 2.4; q = np.sqrt((i + .5) / 46); w.teil(rohr(spline(a3([o.v(cos(a) * .035 * q, .0, sin(a) * .035 * q), o.v(cos(a) * .10 * q, .14, sin(a) * .10 * q), o.v(cos(a) * (.13 * q + .02), .30, sin(a) * (.13 * q + .02)), o.v(cos(a) * .085 * q + r.uniform(-.02, .02), .46 + .06 * r.random() - .10 * q, sin(a) * .085 * q)]), 3), lambda t: .0085 * (1 - .6 * t), 4, 'halm', c if i % 3 else farbe(c, .7)), 'Staff')
    return o.v(0, .2, 0), o
def stab_ring(w, bauen, r=.12, zacken=8, glocken=2, **k):
    """Priesterstab: offener Ring, in der Mitte das Zeichen; bauen(kn, mitte, ort)."""
    p = w.p; s, ax, o = stab(w, **k); c = o.v(0, .03 + r, 0); w.knochen('Stern', 'Staff', c); w.teil(o.m(rohr([ei_(a) * r + V3(0, .03 + r, 0) for a in np.linspace(0, TAU, 45)[:-1]], .0165, 9 / S.q, 'metall', p['M'], geschlossen=True)), 'Staff'); [w.teil(o.m(dorn(tuple(ei_(a) * r + V3(0, .03 + r, 0)), tuple(ei_(a) * (r + .06) + V3(0, .03 + r, 0)), .013, p['M'], p['MH'], n=6, seg=3, stoff='metall')), 'Staff') for a in (np.arange(zacken) + .5) * TAU / zacken]; bauen('Stern', c, o)
    for i in range(glocken): t = 1 if i % 2 else -1; e = o.v(t * r * 1.05, .03 + r * .75, 0); kn = w.knochen(f'Glocke{t}', 'Staff', e, (60, 3.2, 1.2)); w.spitze[kn] = V3(0, -.10, 0); w.teil(rohr([e, e - V3(0, .045, 0)], .0035, 5 / S.q, 'seil', p['B']), kn); glocke(w, kn, e - V3(0, .068, 0), .030)
    return c, o
def dreizack(w, c1=None, spitzen=True, gr=1.0, **k):
    p = w.p; s, ax, o = stab(w, **{**dict(oben=.76), **k}); kelch(w, o); w.knochen('Stern', 'Staff', o.v(0, .10, 0))
    for j, L in enumerate(([(0, 0, 0), (0, .20, 0), (0, .32, 0)], [(0, .03, 0), (.09, .07, 0), (.135, .14, 0), (.115, .28, 0)], [(0, .03, 0), (-.09, .07, 0), (-.135, .14, 0), (-.115, .28, 0)])): L = [o.v(*(V3(*q) * gr)) for q in L]; w.teil(rohr(spline(a3(L), 5), lambda t: .022 - .005 * t, 10 / S.q, 'metall', p['M']), 'Staff'); e = L[-1]; w.teil(kris(e - ax * .015, e + ax * (.19 if j == 0 else .14), .030, 4, c1 or p['G'], '#ffffff', .30, .7), 'Staff', None, leucht(w, .7), rund=False); [w.teil(dorn(e + ax * .01, e - ax * .045 + o.A[:, 0] * t * .055, .014, p['M'], p['MH'], n=6, seg=3, stoff='metall'), 'Staff') for t in (1, -1)]
    w.teil(kugelteil(o.v(0, .10, .030), .034, '#ffffff', 16), 'Stern', glas(w, o.v(0, .10, .030), .034), leucht(w)); return o.v(0, .1, 0), o


# ------------------------------------------------------------------ Schwebendes über der linken Hand
def sp(w): return w.P['Spell'].copy()
def zauber_flamme(w, h=.26, r=.080, gesicht=False):
    c = sp(w); w.knochen('Flamme2', 'Spell', c - V3(0, .06, 0)); flammen(w, c - V3(0, .035, 0), 'Flamme2', h, r, 10)
    if gesicht: [w.teil(kugelteil(c + V3(s * .026, .035, r * .92), (.012, .018, .006), '#2a1018', 8), 'Flamme2') for s in (1, -1)]
def zauber_kopf(w, bauen, gr=.17): bauen(w, 'Spell', Ort(sp(w), (0, 0, 1), (0, 1, 0), gr))
def zauber_planet(w, r=.085): c = sp(w); w.knochen('Bahn', 'Spell', c); planet(w, 'Bahn', c, r, 1, True); p = w.p; [planet(w, 'Bahn', c + V3(cos(a) * r * 2.1, .03 * sin(a * 2), sin(a) * r * 2.1), .018 + .006 * i, i) for i, a in enumerate(np.arange(3) * TAU / 3)]
def zauber_sanduhr(w, gr=1.0):
    p = w.p; c = sp(w); w.teil(dreh(spline([(0, -.11), (.062, -.11), (.066, -.07), (.036, -.025), (.010, 0), (.036, .025), (.066, .07), (.062, .11), (0, .11)], 4)[::-1], 24, 'weiss', '#ffffff', streu=0).t(*c), 'Spell', lambda P, N, C: np.clip(lin(p['GH']) * .55 + lin(p['G']) * np.where((P[:, 1] < c[1] - .045) | ((P[:, 1] > c[1] + .01) & (P[:, 1] < c[1] + .06)), .8, .05)[:, None], 0, 1), lambda P, N, C: lin(p['G']) * np.where((P[:, 1] < c[1] - .045) | ((P[:, 1] > c[1] + .01) & (P[:, 1] < c[1] + .06)), .9, .08)[:, None]); [w.teil(reif(c + V3(0, y, 0), (0, 1, 0), .076, .024, .012, p['M'], 26), 'Spell') for y in (-.12, .12)]; [w.teil(rohr([c + V3(cos(a) * .078, -.12, sin(a) * .078), c + V3(cos(a) * .078, .12, sin(a) * .078)], .0075, 6, 'metall', p['MH']), 'Spell') for a in np.arange(4) * TAU / 4]; w.knochen('Bahn', 'Spell', c); [w.teil(_stern3(.022, .009, 4, p['GH']).mat(np.diag([1, 1, k])).t(*(c + V3(cos(a) * .15, 0, sin(a) * .15))), 'Bahn', None, leucht(w), rund=False) for a in np.arange(5) * TAU / 5 for k in (1, -1)]
def zauber_kessel(w):
    p = w.p; c = sp(w); w.teil(dreh(spline([(0, -.10), (.075, -.095), (.115, -.03), (.095, .045), (.100, .060), (.112, .066), (.098, .066), (.086, .045), (.100, -.02), (.0, -.08)], 3), 30, 'eisen', '#4a4458').t(*c), 'Spell'); w.teil(kugelteil(c + V3(0, .040, 0), (.096, .022, .096), '#ffffff', 20), 'Spell', lambda P, N, C: C * lin(p['G']), leucht(w)); w.teil(reif(c + V3(0, .060, 0), (0, 1, 0), .106, .018, .012, p['M'], 28), 'Spell'); [w.teil(dorn(c + V3(cos(a) * .075, -.08, sin(a) * .075), c + V3(cos(a) * .10, -.145, sin(a) * .10), .016, '#4a4458', p['M'], n=6, seg=3, stoff='eisen'), 'Spell') for a in np.arange(3) * TAU / 3]
    for i in range(5): kn = w.knochen(f'Blase{i}', 'Spell', c + V3(0, .06, 0)); a = i * 2.4; w.teil(kugelteil(c + V3(cos(a) * .05, .06, sin(a) * .05), .018 + .008 * (i % 3), p['GH'], 10), kn, None, leucht(w, .8)); w.takt.append(lambda c_, kn=kn, i=i: (w.schieb(c_, kn, lambda q, m=runden(w, c_, .5): (0 * q, .20 * ((q * m + i / 5) % 1), 0 * q)), w.dehn(c_, kn, lambda q, m=runden(w, c_, .5): (np.clip(np.sin(np.pi * ((q * m + i / 5) % 1)) * 1.3, .02, 1),) * 3)))
def zauber_herz(w, r=.10):
    p = w.p; c = sp(w); t = np.linspace(0, TAU, 41)[:-1]; F = np.stack([16 * np.sin(t) ** 3, 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)], 1) / 16 * r; kn = w.knochen('Herz', 'Spell', c); w.teil(platte(F[::-1], .055, .022, 'weiss', p['A'], woelb=.018).t(*c), kn, lambda P, N, C: misch(C, '#ffffff', .8 * maske(np.hypot(P[:, 0] - c[0] + .045, P[:, 1] - c[1] - .035), .030, .012)), lambda P, N, C: lin(p['G']) * .35 + C * 0); pocht(w, kn, .10, 1.4); bahnring(w, c, r * 1.5)
def zauber_topf(w):
    """Goldtopf mit Münzen."""
    p = w.p; c = sp(w) - V3(0, .02, 0); w.teil(dreh(spline([(0, -.085), (.070, -.08), (.100, -.02), (.085, .045), (.098, .060), (.084, .060), (.074, .040), (.086, -.015), (.0, -.065)], 3), 30, 'eisen', '#33304a').t(*c), 'Spell'); w.teil(reif(c + V3(0, .055, 0), (0, 1, 0), .092, .020, .012, p['M'], 26), 'Spell'); r = np.random.default_rng(4); [w.teil(dreh([(0, -.004), (.024, -.004), (.027, 0), (.024, .004), (0, .004)][::-1], 14, 'metall', '#ffd24a', hart=40).r(*r.uniform(-50, 50, 3)).t(*(c + V3(cos(i * 2.4) * .065 * np.sqrt(i / 20), .055 + .045 * (1 - i / 20), sin(i * 2.4) * .065 * np.sqrt(i / 20)))), 'Spell', None, '#5a3a08') for i in range(20)]
    w.knochen('Bahn', 'Spell', c); [w.teil(dreh([(0, -.004), (.022, -.004), (.025, 0), (.022, .004), (0, .004)][::-1], 14, 'metall', '#ffd24a', hart=40).r(70, a * 57, 0).t(*(c + V3(cos(a) * .145, .06 + .04 * sin(a * 2), sin(a) * .145))), 'Bahn', None, '#5a3a08') for a in np.arange(6) * TAU / 6]
def zauber_kugel(w, r=.085, ring=True, inhalt=None):
    p = w.p; c = sp(w); w.teil(kugelteil(c, r, '#ffffff', 26), 'Spell', glas(w, c, r), leucht(w, .65)); ring and bahnring(w, c, r * 1.75, (0, .4, 1)); w.teil(dreh([(r * .50, -.05), (r * .95, -.05), (r * .90, -.02), (r * .60, .01), (r * .50, .0)], 20, 'metall', p['M']).t(*(c - V3(0, r * .80, 0))), 'Spell'); inhalt and inhalt(c)
def zauber_blume(w, bauen=lotus, r=.11): c = sp(w); bauen(w, 'Spell', c - V3(0, .07, 0), (0, 1, 0), r); w.knochen('Bahn', 'Spell', c); p = w.p; [w.teil(kugelteil(c + V3(cos(a) * r * 1.35, .03 + .04 * sin(2 * a), sin(a) * r * 1.35), .012, p['GH'], 8), 'Bahn', None, leucht(w)) for a in np.arange(6) * TAU / 6]
def zauber_klingen(w, n=6): p = w.p; c = sp(w); w.knochen('Bahn', 'Spell', c); [w.teil(blatt3(c + V3(cos(a) * .10, -.10, sin(a) * .10), (cos(a) * .15, 1, sin(a) * .15), (cos(a), 0, sin(a)), .24, .050, p['M'], p['MH'], 'lanze', 6, .3, 0, .06, 'metall'), 'Bahn', None, leucht(w, .25), rund=False) for a in np.arange(n) * TAU / n]; w.teil(kris(c - V3(0, .09, 0), c + V3(0, .11, 0), .044, 6, p['G'], '#ffffff', .5, .1), 'Spell', None, leucht(w), rund=False)
def zauber_pyramide(w, r=.10):
    p = w.p; c = sp(w); o = Ort(c); V = [(-r, -.07, -r), (r, -.07, -r), (r, -.07, r), (-r, -.07, r), (0, .10, 0)]; kn = w.knochen('Bahn', 'Spell', c); w.teil(flach([tuple(c + V3(*q)) for q in V], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 2, 1), (0, 3, 2)], np.ones((6, 3)) * lin(p['MH'])), kn, lambda P, N, C: C * (.75 + .25 * np.sign(np.sin((P[:, 1] - c[1]) * 210)))[:, None], lambda P, N, C: lin(p['G']) * (.9 * maske(P[:, 1], c[1] + .045, c[1] + .06))[:, None], rund=False); w.teil(kugelteil(c + V3(0, .16, 0), .026, p['GH'], 12), kn, None, leucht(w)); [w.teil(kris(c + V3(sx * r, -.13, sz * r), c + V3(sx * r * 1.05, .0, sz * r * 1.05), .014, 4, p['G'], '#ffffff', .5, .1), 'Spell', None, leucht(w, .7), rund=False) for sx in (1, -1) for sz in (1, -1)]


# ------------------------------------------------------------------ weitere Begleiter und Umhänge
def drachling(w, kn, o, c0, c1, je=2.2, feuer=True, schwanz=True):
    """Kleiner Drache mit Lederflügeln, Blick +z; spuckt eine kleine Flamme."""
    p = w.p; g = w.g('tierchen', 'schuppen', anteil=1.0, vox=.0085, k=.015, amp=.7, mass=.3); o.kette(g, kn, [(0, -.10, -.45, .15), (0, -.02, -.05, .28), (0, .12, .28, .17), (0, .34, .42, .14)], c0, k=.10); o.ei(g, kn, (0, -.16, .02), (.20, .17, .30), c1, k=.05); k = Ort(o.v(0, .40, .50), o.d(0, .02, 1), o.d(0, 1, 0), o.gr * .52); drachenkopf(w, g, kn, k, c0, c1)
    if schwanz: S1 = w.knochen(f'{kn}S', kn, o.v(0, -.10, -.45)); o.kette(g, S1, [(0, -.10, -.45, .15), (0, -.20, -.80, .10), (.05, -.12, -1.12, .06), (.10, .06, -1.36, .015)], c0, k=.06); w.teil(blatt3(o.v(.09, .04, -1.30), o.d(.1, .5, -1), o.d(0, 1, -.3), .30 * o.gr, .24 * o.gr, p['M'], p['MH'], 'lanze', 4, .2, 0, .05, 'metall'), S1, rund=False); w.takt.append(lambda c: w.dazu(c, S1, lambda q, m=runden(w, c, .9): (8 * sin(q * TAU * m + 1), 18 * sin(q * TAU * m), 0 * q)))
    [w.teil(dorn(o.v(0, .24 - .10 * i, .12 - .20 * i), o.v(0, .42 - .11 * i, .02 - .22 * i), .035 * o.gr, p['M'], p['MH'], n=5, seg=2, stoff='knochen'), kn) for i in range(3)]; [o.kette(g, kn, [(s * .14, -.18, z, .08), (s * .20, -.38, z + .08, .05), (s * .20, -.44, z + .18, .03)], c0, k=.04) for s in (1, -1) for z in (-.20, .16)]
    for s in (1, -1):
        b = w.knochen(f'{kn}F{s}', kn, o.v(s * .16, .16, .08)); T = [o.v(s * x, y, z) for x, y, z in ((1.30, .50, -.10), (1.15, .02, -.55), (.68, -.08, -.68), (.18, .02, -.45))]; W_ = o.v(s * .66, .52, .10); Bs = [W_, W_, W_, o.v(s * .16, .16, .08)]
        def fo(u, v, T=T, Bs=Bs): x = np.clip(v, 0, 1) * 3; i = np.clip(x.astype(int), 0, 2); f = (x - i)[..., None]; a = a3(Bs)[i] * (1 - f) + a3(Bs)[i + 1] * f; e = a3(T)[i] * (1 - f) + a3(T)[i + 1] * f; return a + (e - a) * (u[..., None] * (1 - .22 * np.sin(np.pi * f)))
        m, _, uv = tuch(fo, lambda u, v, b=b: {b: 1 + 0 * u}, 6, 15, .006, 'leder'); w.teil(m, b, lambda P, N, C, uv=uv: C * rampe((c0, c1, c1), uv(P)[:, 0]), lambda P, N, C, uv=uv: lin(p['G']) * (.4 * maske(uv(P)[:, 0], .75, 1.0))[:, None], rund=False); w.teil(rohr([o.v(s * .14, .14, .08), W_, T[0]], lambda t: (.060 - .035 * t) * o.gr, 6, 'leder', c0), b); [w.teil(rohr([W_, t], lambda x: .020 * o.gr * (1 - .7 * x), 4, 'leder', c0), b) for t in T[1:3]]; w.takt.append(lambda c, b=b, s=s: w.dazu(c, b, lambda q, m=runden(w, c, je): (0 * q, 0 * q, s * (34 * sin(q * TAU * m) + 4))))
    if feuer: fl = w.knochen(f'{kn}G', kn, k.v(0, -.10, 1.0)); flammen(w, k.v(0, -.10, .98), fl, .42 * o.gr, .10 * o.gr, 5, k.d(0, -.05, 1), 2); w.takt.append(lambda c: w.dehn(c, fl, lambda q, m=runden(w, c, .5): (np.clip(1.6 * sin(q * TAU * m) - .3, .02, 1.2),) * 3))
def schuppenmantel(w, c0, c1, lagen=4, l=.15, br=.12): schulterfedern(w, c0, [c1, farbe(c1, .8)], l, lagen, 9, 'metall', 'oval', br=br)
def teppich(w, y=-.02, gr=1.0):
    """Fliegender Teppich mit Muster, Fransen und wellendem Rand."""
    p = w.p; K = [w.knochen(f'Teppich{i}', 'Root', (0, y, (.44 - .22 * i) * gr)) for i in range(5)]
    def fo(u, v): x = (v - .5) * .94 * gr; z = (.5 - u) * 1.36 * gr; e = np.abs(u - .5) * 2; return np.stack([x, y + .10 * e ** 5 * np.where(u < .5, 1, .6) + .012 * np.sin(u * 14), z], -1)
    ge = lambda u, v: (lambda x: {K[i]: np.clip(1 - np.abs(x - i), 0, 1) for i in range(5)})(np.clip(u * 5 - .5, 0, 4)); m, g_, uv = tuch(fo, ge, 26, 18, .022, 'samt')
    def mal(P, N, C):
        u, v = uv(P).T; X = (v - .5) * .94; Z = (u - .5) * 1.36; r = np.maximum(np.abs(X) / .47, np.abs(Z) / .68); C = C * lin(p['A']); C = misch(C, p['B'], maske(np.abs(r - .84), .075, .060)); C = misch(C, p['M'], maske(np.abs(np.abs(r - .84) - .085), .014, .008)); d = np.abs(X) / .30 + np.abs(Z) / .46; C = misch(C, p['D'], maske(d, 1.0, .96)); C = misch(C, p['M'], maske(np.abs(d - 1.0), .045, .025)); C = misch(C, p['L'], maske(d, .56, .52)); C = misch(C, p['B'], maske(d, .30, .26)); C = misch(C, p['MH'], maske(np.abs(np.sin(X * 34) * np.sin(Z * 34)), .82, .92) * maske(np.abs(r - .84), .06, .05)); return misch(C, p['MH'], _motiv(w.mu, X, Z, .085))
    w.teil(m, g_, mal, lambda P, N, C: lin(p['G']) * (.55 * maske(np.abs(np.abs(uv(P)[:, 1] - .5) * 2 - .96), .035, .01))[:, None], rund=False)
    for e, k in ((0, K[0]), (1, K[4])): [w.teil(rohr([(x * gr, y + .085 * (1 if e == 0 else .6), (.68 if e == 0 else -.68) * gr), (x * gr * 1.02, y + .05, (.76 if e == 0 else -.76) * gr), (x * gr * 1.03, y - .02, (.80 if e == 0 else -.80) * gr)], lambda t: .010 * (1 - .4 * t), 4, 'seil', p['MH']), k) for x in np.linspace(-.45, .45, 17)]
    for sx in (1, -1):
        for sz, k in ((1, K[0]), (-1, K[4])): q = V3(sx * .47, y + .06, sz * .68) * [gr, 1, gr]; w.teil(kugelteil(q, .030, p['M'], 10, 'metall'), k); w.teil(dreh(spline([(0, .02), (.018, .0), (.028, -.10), (0, -.10)], 3)[::-1], 10, 'seil', p['B']).t(*(q - V3(0, .03, 0))), k)
    w.takt.append(lambda c: [w.schieb(c, k, lambda q, i=i, m=runden(w, c, .7): (0 * q, .030 * (.5 + KRAFT.get(c, 1)) * sin(q * TAU * m - i * 1.1), 0 * q)) for i, k in enumerate(K)] + [w.dazu(c, k, lambda q, i=i, m=runden(w, c, .7): (7 * (.5 + KRAFT.get(c, 1)) * cos(q * TAU * m - i * 1.1), 0 * q, 0 * q)) for i, k in enumerate(K)])
def runen(w, n=7, R=.62, y=1.0, gr=.10, je=.10, name='Rune', hoch=.05):
    """Kreisende Runensteine mit leuchtendem Zeichen."""
    p = w.p; k0 = w.knochen('Gastr', 'Root', (0, y, 0)); dreher(w, k0, 'y', je)
    for i in range(n):
        a = i * TAU / n; e = V3(np.sin(a), 0, np.cos(a)); c = e * R + V3(0, y + .10 * np.sin(i * 2.4), 0); kn = w.knochen(f'Gastr{i}', k0, c); o = Ort(c, e, (0, 1, 0), gr); w.teil(o.m(quader(.62, .92, .16, 'eisen', .10, None, p['D'])), kn); huepft(w, kn, hoch, .4, i * 1.7, weg=False); Z = [[(-.14, -.28), (-.14, .28), (.16, .10), (-.14, -.04)], [(0, -.30), (0, .30)], [(-.16, -.26), (0, .26), (.16, -.26)], [(-.14, .28), (.14, .06), (-.14, -.10), (.14, -.30)], [(-.15, -.26), (.15, .26), (.15, -.26), (-.15, .26)]][i % 5]; [w.teil(rohr([o.v(x, yy, .09 * s) for x, yy in Z], .038 * gr, 5, 'weiss', p['GH']), kn, None, leucht(w)) for s in (1, -1)]
def rohre(w, n=2):
    """Dampfrohre auf dem Rücken mit Messing und Glut."""
    p = w.p; b = w.breit; sy = w.P['Arm1'][1]; w.teil(quader(.34, .36, .16, 'eisen', .04, None, '#4a4660').t(0, sy - .14, -.27 * b), 'Body'); w.teil(kugelteil((0, sy - .14, -.36 * b), (.085, .085, .03), '#ffffff', 18), 'Body', glas(w, (0, sy - .14, -.36 * b), .085), leucht(w)); w.teil(reif((0, sy - .14, -.355 * b), (0, 0, 1), .092, .03, .014, p['M'], 26, vorn=(0, 1, 0)), 'Body')
    for s in (1, -1):
        for j in range(n): x = s * (.09 + .12 * j); h = .46 - .13 * j; w.teil(dreh(spline([(.040, 0), (.040, h), (.056, h + .02), (.056, h + .07), (.044, h + .07), (.036, h + .02)], 2), 16, 'metall', p['M'] if j else '#5a5670').r(-9, 0, -s * (8 + 7 * j)).t(x, sy - .02, -.28 * b), 'Body'); w.teil(kugelteil((x + s * np.sin(D2(8 + 7 * j)) * (h + .05), sy - .02 + (h + .045) * .97, -.28 * b - np.sin(D2(9)) * (h + .05)), .036, p['GH'], 10), 'Body', None, leucht(w))
def phiolen(w, n=6):
    p = w.p; F = ('#5effa0', '#ffb04a', '#ff5a8a', '#6ad8ff', '#d88aff', '#fff06a')
    for i in range(n): a = D2(-75 + 150 * i / (n - 1)); q = V3(np.sin(a) * .300 * w.breit, w.gy - .055 - .01 * (i % 2), np.cos(a) * .262 * w.breit + .02); w.teil(dreh(spline([(0, -.05), (.024, -.045), (.026, .0), (.012, .025), (.012, .045), (0, .045)], 3)[::-1], 12, 'weiss', F[i % 6], streu=0).t(*q), 'Body', None, lambda P, N, C: C * .65); w.teil(kugelteil(q + V3(0, .052, 0), .014, '#8a5a34', 8, 'rinde'), 'Body'); w.teil(reif(q + V3(0, .012, 0), (0, 1, 0), .021, .012, .005, p['M'], 12), 'Body')
def ketten(w, n=9, y=None, R=.30, c=None):
    p = w.p; y = y or w.gy - .04
    for s in (1, -1):
        A = [V3(s * .06, y, R * .86), V3(s * .17, y - .13, R * .92), V3(s * .28, y, R * .42)]; Q = spline(a3(A), 6); [w.teil(reif(Q[i], Q[i + 1] - Q[i - 1] if i % 2 else np.cross(Q[i + 1] - Q[i - 1], (0, 1, 0)) + (Q[i + 1] - Q[i - 1]) * .2, .019, .010, .006, c or p['M'], 10), 'Body') for i in range(1, len(Q) - 1)]
