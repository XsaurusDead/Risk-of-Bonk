"""Die große begehbare Pyramide mit Portalbau, Halle und Schacht und die kleine begehbare Pyramide. Maße nach layout4.js."""
from wueste import *
from m_tempel import obelisk, fahne
from m_statuen import goettin, schurz
G = 'Pyramide und Tempel'


class Sammel:
    """Fängt ein Modell als ein einziges Netz auf, damit es Teil eines größeren werden kann."""
    def __init__(s): s.m = M(); s.clips = []
    def __iadd__(s, m): s.m = s.m + m; return s
    def teil(s, m, *a, **k): s.m = s.m + m
    tuch = wiege = teil
def als_netz(fn): k = Sammel(); fn(k); return k.m


def pyrwand(Sb, H, reihen, feld, seed=1, tor=0.0, torh=0.0, y1=None, farben=STEINE, stoff='stein', g=0.0, f=0.07, vor=0.09, y0=0.0, innen=False, mal='mauer'):
    """Eine Seite einer Pyramide aus versetzten Steinlagen (Vorderseite +z), unten mittig ein Durchlass. innen: Blick von unten (Decke)."""
    h = Sb / 2; y1 = H if y1 is None else y1; w = lambda y: h * (1 - y / H); n = norm(A(0, h / H, 1.0)[None])[0]; P3 = lambda x, y, d=0.0: A(x, y, h - y * h / H) + n * d; r = rng(seed); rh = H / reihen; out = []
    reihe = [i for i in range(reihen) if i * rh >= y0 - 1e-6 and i * rh < y1 - 1e-6]
    if S.art not in ('voll', 'pc'):
        k = je(q=3, pcf=6, qf=6); i = 0; m = M()
        while i < len(reihe):
            a = reihe[i] * rh; j = min(len(reihe), i + (k if a >= torh - 1e-6 else max(1, int(round((torh - a) / rh))))); b = min(H, reihe[j - 1] * rh + rh)
            for s0, s1 in ([(-1, -1), (1, 1)] if tor and a < torh - 1e-6 else [(-1, 1)]):
                xa0, xb0 = (-w(a), w(a)) if s0 != s1 else (-w(a), -tor / 2) if s0 < 0 else (tor / 2, w(a)); xa1, xb1 = (-w(b), w(b)) if s0 != s1 else (-w(b), -tor / 2) if s0 < 0 else (tor / 2, w(b)); m = m + feld4(P3(xa0, a), P3(xb0, a), P3(xb1, b), P3(xa1, b), mal if not g else stoff, farben[0], 3 * rh if not g else rh * 3, 1, g=g, streu=0.0, seed=seed + i, u0=0.37 * i)
            i = j
        return m
    V, N, U, C, Fl = [], [], [], [], []; hv = STREIFEN[stoff][3]; sk = hv / (rh * 1.03 * np.hypot(1, h / H)); q = 0
    for i in reihe:
        a, b = i * rh, (i + 1) * rh; zu = tor and a < torh - 1e-6; seiten = [(-w(a), -w(b), -tor / 2, -tor / 2), (tor / 2, tor / 2, w(a), w(b))] if zu else [(-w(a), -w(b), w(a), w(b))]
        for l0, l1, r0, r1 in seiten:
            m = max(1, int(round((r0 - l0) / feld))); x = np.cumsum(np.r_[0, r.uniform(0.72, 1.28, m)]); x = x / x[-1] * (r0 - l0) + l0; x = x + ((i % 2) * 0.33 * feld if m > 2 else 0) * (np.arange(m + 1) > 0) * (np.arange(m + 1) < m); lo, hi_ = max(l0, l1), min(r0, r1); x = np.r_[l0, x[(x > lo + 0.4) & (x < hi_ - 0.4)], r0]
            for xa, xb in zip(x[:-1], x[1:]):
                xa1 = l1 if xa == l0 else xa; xb1 = r1 if xb == r0 else xb; e = vor * r.uniform(0.35, 1.0) * (1 if r.random() > 0.06 else -0.6); c = lin(farben[int(r.integers(len(farben)))]) * r.uniform(0.90, 1.08); L = [(xa, a), (xb, a), (xb1, b), (xa1, b)]; mi = np.mean(L, 0); ri = [(0.0, 0.0), (f, e)] if S.art == 'pc' else [(0.0, 0.0), (f * 0.45, e * 0.85), (f * 1.1, e)]; ko = r.integers(0, 4) if r.random() < 0.45 else -1; ke = r.uniform(1.5, 4.0); u0 = r.uniform(0, 9); lagen = []
                for ein, d in ri:
                    Q = [A(px + np.sign(mi[0] - px) * min(ein * (ke if j == ko and ein > f * 0.5 else 1), abs(xb - xa) * 0.4), py + np.sign(mi[1] - py) * ein * (0.6 * ke if j == ko and ein > f * 0.5 else 1)) for j, (px, py) in enumerate(L)]; lagen.append([(P3(*k, d), k) for k in Q])
                def flaeche4(E, nn, hell):
                    nonlocal q
                    for p, k in E: V.append(p); N.append(nn); U.append(((k[0] + u0) * sk, (k[1] - a) * sk * np.hypot(1, h / H) + 0.01 * hv)); C.append(c * hell)
                    Fl.extend([(q, q + 1, q + 2), (q, q + 2, q + 3)]); q += 4
                for l_, (u_, o_) in enumerate(zip(lagen[:-1], lagen[1:])):
                    for j in range(4): E = [u_[j], u_[(j + 1) % 4], o_[(j + 1) % 4], o_[j]]; nn = np.cross(E[1][0] - E[0][0], E[2][0] - E[0][0]); nn = norm(nn[None])[0]; flaeche4(E, norm((nn * (1 - .5 * l_) + n * (.6 + .5 * l_))[None])[0], (.50 if l_ == 0 else .98) + .20 * max(0, nn[1]))
                flaeche4(lagen[-1], n, 1.0)
    U = np.array(U); return M(np.array(V), np.array(N), uv(stoff, U[:, 0] / STREIFEN[stoff][3] * hv, U[:, 1], 0.0), np.array(C), np.full(len(V), g), np.array(Fl))


def _figur(k, h, d, kr, **o):
    """Relieffigur für die langen Hallenwände: in der Vollfassung mit den gröberen Umrissen der PC-Fassung."""
    if S.art != 'voll' or h > 2: return figur(k, h, d, kr, **o)
    S.art = 'pc'
    try: return figur(k, h, d, kr, **o)
    finally: S.art = 'voll'
def innenwand(b, h, tor=0.0, torh=0.0, seed=1, figuren_=True, abs_=(LAPIS, KARNEOL)):
    """Hallenwand (Vorderseite +z, Unterkante 0, Breite b): Quader, Sockelborte, Schriftband, Hohlkehle, Relieffiguren. tor: Öffnung in der Mitte."""
    def frei(x0, x1, y0, y1):
        if not tor or y0 >= torh - 0.02: return [(x0, x1, y0, y1)]
        L = []; y2 = min(y1, torh)
        if x0 < -tor / 2: L.append((x0, min(x1, -tor / 2), y0, y1))
        if x1 > tor / 2: L.append((max(x0, tor / 2), x1, y0, y1))
        if y1 > torh + 0.02 and x1 > -tor / 2 and x0 < tor / 2: L.append((max(x0, -tor / 2), min(x1, tor / 2), torh, y1))
        return L
    n = 5; out = quaderwand(b, h, n, 2.2, seed, [ST, HELLS, '#e6bc84'], 0.10, 0.02, frei=frei, cm=HELLS, fein=0.2, ab=0, grob=True); teile_ = [(0, b)] if not tor else [(s * (b / 2 + tor / 2) / 2, (b - tor) / 2) for s in (-1, 1)]; k = h / 3.9
    for x, w in teile_:
        out = out + (inschrift(w, .52 * k, seed + 3 + int(x), int(w / .75), HELLS, abs_[0], .03) if S.art == 'voll' and seed % 2 == 0 else fries(w, .52 * k, 'hiero', c=HELLS)).t(x, 2.92 * k, .055) + fries(w, .30 * k, 'gold').t(x, .30 * k, .045)
        if not fern(): out = out + sum((zier(w, .05, .07, GOLD).t(x, y * k, .035) for y in (2.61, 3.23, .50, .11)), M())
        if figuren_ and nah():
            m = max(1, int(w / je(voll=2.6, pc=3.4, q=7.0))); L = ('falke', 'mensch', 'schakal', 'ibis', 'katze', 'mensch'); K = ('sonne', 'federn', None, 'sonne', None, 'weiss')
            for i in range(m): j = (i + seed) % 6; ff = _figur(L[j], 1.62 * k, .06, K[j], stab=j != 1, rock=[GOLD, CREME_, TUERKIS][i % 3]); xx = x + (i + .5 - m / 2) * w / m; out = out + (ff if (xx if tor else i - m / 2 + .4) < 0 else ff.sx()).t(xx, .58 * k, .035)
    return out + (hohlkehle(b, .44 * k, .16, blatt=je(voll=.40, pc=.6), geh=(0, 0), rundstab=nah()).t(0, h - .44 * k, .02) if not fern() else fries(b, .44 * k, 'borte').t(0, h - .22 * k, .05))


def sternendecke(hi, H, hoehe, seed, n=40, reihen=10):
    """Innendecke über der Halle, gemalt wie in einem Königsgrab: nachtblaue Kassetten, zur Spitze dunkler, regelmäßige Reihen goldener Sterne, ein Sternbild je Seite
    (Goldlinien, große Sterne), Goldrippen mit Lapisborte. Vorderseite nach unten innen; steht wie eine Pyramidenseite über z = +hi."""
    h = hi; w = lambda y: h * (1 - y / H); nn = -norm(A(0, h / H, 1.0)[None])[0]; P3 = lambda x, y, d=0.0: A(x, y + hoehe, h - y * h / H) + nn * d; r = rng(seed); m = M(); k = je(voll=reihen, pc=reihen, q=5, pcf=3, qf=2); gr = hi / 26
    al = np.degrees(np.arctan2(nn[1], nn[2])); auf = lambda d, x, y, t=.02: d.r(-al, 0, 0).t(*P3(x, y, t))
    for i in range(k):
        a, b = i * H / k, (i + 1) * H / k; f = feld4(P3(w(a), a), P3(-w(a), a), P3(-w(b), b), P3(w(b), b), 'email', '#ffffff', (b - a) * 1.5, je(voll=24, pc=8, q=4), .25, streu=0); t = np.clip((f.P[:, 1] - hoehe) / H, 0, 1); f.C = rampe(['#4a7ce0', '#2f57c4', '#22409e', '#182c78'], np.clip(t + (.07 if i % 2 else 0), 0, 1)) * (.93 + .14 * r.random(len(t)))[:, None]; m = m + f.stoff('himmel')
    if nah():
        gb = M()   # Goldrippen im selben leuchtenden Stoff wie die Malerei: sonst stünden sie als schwarze Striche vor dem Blau
        for q in range(1, 5): y = q * H / 5; gb = gb + rohr([P3(-w(y), y, .05), P3(w(y), y, .05)], .10 * max(.6, gr), seg(8, 5, 4), 'metall', GOLD, 1., zu=False)
        for x in (-2 / 3, -1 / 3, 0, 1 / 3, 2 / 3)[::je(voll=1, pc=1, q=2)]: gb = gb + rohr([P3(x * w(.02 * H), .02 * H, .04), P3(x * w(.8 * H), .8 * H, .04)], .065 * max(.6, gr), seg(8, 4, 3), 'metall', GOLD2, 1., zu=False)
        gb = gb + rohr([P3(h, 0, .05), P3(0, H, .05)], .17 * max(.6, gr), seg(10, 6, 4), 'metall', GOLD, 1., zu=False); m = m + gb.stoff('himmel')
    st = M(); z = lambda x, y, g_, c='#ffd98a', t=.03: auf(platte(np.array(stern2d(5, g_, g_ * .42)), .05, .015, 'weiss', c, unten=False) if S.art == 'voll' else lochplatte(np.array(stern2d(5, g_, g_ * .42)), [], .05, 'weiss', c), x, y, t)
    ab = 2.05 * gr * je(voll=1, pc=1, q=1.45, pcf=2.2, qf=3.2); nr = int(.86 * H / ab)   # Sternreihen, versetzt
    for j in range(nr):
        y = (j + .55) * ab; b = w(y) - .5 * gr; nx = int(2 * b / ab)
        for i in range(nx): x = (i + .5 - nx / 2 + (.25 if j % 2 else -.25)) * ab; st = st + z(x + r.normal(0, .05) * gr, y, gr * r.uniform(.20, .27) * je(voll=1, pc=1, q=1.15, pcf=1.6, qf=2.2), ['#ffd98a', '#ffe9b8', '#ffc968'][int(r.integers(3))]) if abs(x) < b - .3 * gr else M()
    if nah():   # Sternbild: Goldlinien zwischen großen Sternen
        B = [[(-.42, .16), (-.30, .30), (-.12, .27), (0, .40), (.14, .30), (.30, .34), (.40, .18)], [(-.36, .34), (-.20, .20), (0, .26), (.18, .14), (.36, .24), (.24, .42)], [(-.30, .14), (-.24, .32), (-.06, .44), (.10, .34), (.06, .18), (.28, .12)], [(-.38, .22), (-.22, .38), (-.04, .30), (.12, .42), (.26, .28), (.42, .30)]][seed % 4]; L = [(x * h, y * H) for x, y in B]
        m = m + sum((rohr([P3(*p, .07), P3(*q, .07)], .035 * max(.6, gr), seg(6, 4, 3), 'metall', '#ffe08a', 1., zu=False) for p, q in zip(L, L[1:])), M()).stoff('himmel'); st = st + sum((z(x, y, gr * .62, '#fff0c0', .08) for x, y in L), M())
    return m + st.stoff('stern')


def rosette(r, c):
    """Eingelegte Bodenrosette: Goldring, Schmelzscheibe, Lotusblätter und Sonnenherz."""
    k = je(voll=40, pc=20); sch = lambda q, y, st, f, g: dreh([(q, y), (0, y)], k / max(S.q, 1e-6), st, f, g, laengs=False, hohl=False); b = np.array([(0, .10), (.075, .22), (.10, .36), (.055, .50), (0, .60), (-.055, .50), (-.10, .36), (-.075, .22)]) * r / .66
    m = sch(r, 0, 'metall', GOLD, 1.) + sch(r * .91, .004, 'email', c, .3) + sch(r * .20, .012, 'metall', GOLD, 1.) + sch(r * .11, .015, 'email', KARNEOL if c != KARNEOL else LAPIS, .3)
    return m + sum((lochplatte(b, [], 0, *(('metall', GOLD) if i % 2 == 0 else ('email', CREME_)), g=1. if i % 2 == 0 else .3).r(-90, 0, 0).r(0, i * 45, 0).t(0, .008, 0) for i in range(8)), M())
def alles_behalten(strahlen=0):
    """Ersetzt ausmisten(): aus den geschlossenen Hallen findet kein Strahl ins Freie, ihre Wände würden sonst gestrichen."""
    return 0


def hallenboden(hi, fliese=2.0, loch=None, seed=1):
    """Plattenboden mit Fasen, Einlagen und (bei der großen Halle) Goldring um das Loch."""
    n = int(round(2 * hi / fliese)); f = 2 * hi / n; m = M(); g = rng(seed); FA = [HELLS, OCKER]; V, N, U, C, F = [], [], [], [], []; k = STREIFEN['stein'][3] / (f * 1.02)
    if not nah(): n = n // 2 * 2; schritt = 1 if loch is not None or S.art == 'pcf' else 2
    for i in range(n):
        for j in range(n):
            x, z = -hi + (i + .5) * f, -hi + (j + .5) * f
            if loch and np.hypot(x - loch[0], z - loch[1]) < loch[2] + f * .75: continue
            c = lin(FA[(i + j) % 2]) * g.uniform(.90, 1.06); a = f / 2; R = [(a, .012, .62), (a - .03, .04, 1.05)] if S.art == 'voll' else [(a, .04, 1.0)]; u0 = g.uniform(0, 9); q = len(V)
            for b, y, hell in R:
                for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1)): V.append((x + sx * b, y, z + sz * b)); N.append((0, 1, 0)); U.append((u0 + sx * b * k, (b * sz + a) * k)); C.append(c * hell)
            if len(R) > 1: F += [t for s in range(4) for t in ((q + s, q + (s + 1) % 4, q + 4 + (s + 1) % 4), (q + s, q + 4 + (s + 1) % 4, q + 4 + s))]; q += 4
            F += [(q, q + 1, q + 2), (q, q + 2, q + 3)]
            if S.art in ('voll', 'pc') and (i * 7 + j * 3) % 11 == 0: m = m + rosette(.66, [LAPIS, KARNEOL, TUERKIS][(i + j) % 3]).t(x, .044, z)
    U = np.array(U); m = m + M(np.array(V), np.array(N, float), uv('stein', U[:, 0], U[:, 1], 0.), np.array(C), None, np.array(F))
    if loch:
        x, z, r = loch; nr = je(voll=72, pc=36, q=20, pcf=14, qf=12); t = np.linspace(0, TAU, nr + 1); ring_ = lambda r0, r1, y, st, c, gg: _netzr(np.array([[(np.sin(w) * q, y, np.cos(w) * q) for w in t] for q in np.linspace(r0, r1, 3)]), st, c, gg); m = m + (ring_(r, r + fliese * 1.62, .038, 'stein', ST, 0) + dreh([(r - .02, -.2), (r - .02, .10), (r + .10, .15), (r + .55, .15), (r + .68, .04)], nr / max(S.q, 1e-6), 'metall', GOLD, 1., hart=30, laengs=False, hohl=False)).t(x, 0, z)
        if nah(): m = m + sum((zeichen(q, .40, .02, LAPIS, 'email', .3).r(-90, 0, 0).t(0, .15, r + .55).r(0, i * 30, 0) for i, q in enumerate(('sonne', 'ankh', 'auge', 'feder', 'skarab', 'was', 'stern', 'falke', 'djed', 'kobra', 'berg', 'schilf2'))), M()).t(x, 0, z)
    return m
def _netzr(P, st, c, g): return _netz(P, st, c, g, None, .15, (0, 1, 0))
from wueste import _netz


def gang(tor, h, z0, z1, seed=1):
    """Gang von der Halle nach außen: Wände, Decke und Boden zeigen nach innen."""
    L = z1 - z0; zm = (z0 + z1) / 2; m = M()
    for s in (-1, 1):
        w = quaderwand(L, h, 4, 1.4, seed + s, cm=HELLS, fein=.3, grob=True) + fries(L, h * .16, 'gold').t(0, h * .82, .03) + fries(L, h * .10, 'borte').t(0, h * .10, .03); w = w + (sum((zier(L, .04, .05, GOLD).t(0, y * h, .02) for y in (.905, .735)), M()) if nah() else M()); m = m + w.r(0, -s * 90, 0).t(s * tor / 2, 0, zm)
    return m + feld4((tor / 2, h, z0), (-tor / 2, h, z0), (-tor / 2, h, z1), (tor / 2, h, z1), 'email', '#23409c', 3., 1, .2) + feld4((-tor / 2, .012, z1), (tor / 2, .012, z1), (tor / 2, .012, z0), (-tor / 2, .012, z0), 'mauer', ST, 2.4, 1)


def fackel_innen(a, p, w, seed):
    """Wandfackel: goldener Arm mit Lotuskelch; w = Blickrichtung der Wand."""
    c = np.radians(w); d = A(np.sin(c), 0, np.cos(c)); q = A(*p); a += rohr([q - d * .42 - [0, .42, 0], q - d * .12 - [0, .46, 0], q - [0, .30, 0]], .045, seg(8, 5, 3), 'metall', GOLD2, 1.) + dreh(spline([(0, -.34), (.05, -.33), (.07, -.20), (.15, -.06), (.21, .04), (.18, .05), (0, -.04)], je(voll=3, pc=2, q=1)), seg(18, 8, 5), 'metall', GOLD, 1., laengs=False).t(*q); feuer(a, tuple(q), .17, 1.0, seed, glut_=S.art == 'voll', funken=0, n=je(voll=8, pc=5, q=3, pcf=2, qf=1))


def pharaofigur(h, haut=GOLD, seed=1):
    """Schreitender Pharao mit gekreuzten Armen, Krummstab und Geißel; Höhe h, Fuß y = 0."""
    g = gruppe(.03); goettin(g, 0, h, haut, CREME_, LAPIS, ((.170, .650, .035), (-.045, .715, .110)), ((.170, .665, .035), (-.045, .735, .125))); m = bildwerk(g, (-.30 * h, -.01, -.16 * h), (.30 * h, .90 * h, .24 * h), .0062 * h, (20000, 1900, 380, 130, 70), skal=.5, patina=0) + schurz(h, 0); m = m + pharao(.36 * h, haut, (GOLD, LAPIS), streifen=8, tri=(6000, 520, 120, 40, 30), vox=.014).t(0, .745 * h, -.012 * h)
    if nah(): k = h; m = m + rohr(spline([(-.075 * k, .60 * k, .115 * k), (.075 * k, .86 * k, .10 * k), (.10 * k, .93 * k, .10 * k), (.065 * k, .955 * k, .10 * k), (.045 * k, .925 * k, .10 * k)], je(voll=5, pc=2, q=1)), .009 * k, seg(8, 5, 3), 'metall', GOLD, 1.) + rohr([(.075 * k, .61 * k, .13 * k), (-.085 * k, .88 * k, .11 * k)], .008 * k, seg(8, 5, 3), 'email', LAPIS, .3) + sum((rohr([(-.085 * k, .88 * k, .11 * k), (-(.11 + .012 * i) * k, .84 * k, .12 * k), (-(.115 + .012 * i) * k, .76 * k, .125 * k)], .006 * k, seg(6, 4, 3), 'metall', GOLD, 1.) for i in range(3)), M())
    return m


@modell('Pyramide', 'Große Pyramide', G, 'SG_Pyramide', stufen=2, ao=0.30, misch=.01, note='Begehbar: 60 m breit, 40 m hoch, versetzte Steinlagen, Schriftbänder, Goldmantel, Horusauge, Portalbau mit Kolossen und Obelisken, Halle mit Relieffries und Sternendecke, Schacht; Goldspitze, Flammen und Banner bewegt')
def pyramide(a):
    if not fern(): a.ausmisten = alles_behalten
    Sb, H, tor, hi, wh = 60., 40., 4.2, 26., 3.9; th = 2 * H / 24; h = Sb / 2; nn = norm(A(0, h / H, 1.)[None])[0]; al = np.degrees(np.arctan2(nn[1], nn[2])); auf = lambda y, d=0.: A(0, y, h - y * h / H) + nn * d; g = rng(9); rh = H / 24
    for f in range(4):
        m = pyrwand(Sb, H, 24, 3.0, 800 + f, tor if f == 0 else 0, th, y1=19 * rh) + pyrwand(Sb, H, 24, 2.6, 810 + f, y0=19 * rh, y1=22 * rh, farben=[GOLD, GOLD2, '#ffd878'], stoff='metall', g=1., f=.05, vor=.05)
        for y, gr in ((5.75, KARNEOL), (9.25, LAPIS), (13.25, LAPIS)):   # Schriftbänder auf Lagen 
            b = 2 * h * (1 - (y + .5) * rh / H) - .5; hh = 1.55; q = (inschrift(b, hh * .78, 820 + f + int(y), int(b / 1.45), HELLS, gr, .06) if S.art == 'voll' and f == 0 else fries(b, hh * .78, 'gold' if gr == LAPIS else 'hiero', c='#ffffff' if gr == LAPIS else HELLS)); q = q + (sum((zier(b, .14, .14, GOLD).t(0, s * hh * .45, 0) for s in (-1, 1)), M())); m = m + q.r(-al, 0, 0).t(*auf((y + .5) * rh, .17))
        a += m.r(0, f * 90, 0); a += rohr([(h, 0, h), (h * (1 - 22 / 24), 22 * rh, h * (1 - 22 / 24))], .34, seg(8, 5, 3), 'stein', HELLS, zu=False, band=False).r(0, f * 90, 0)
    a += zeichen('auge', 5.0, .30, GOLD, f=.05).t(0, -2.6, 0).r(-al, 0, 0).t(*auf(27.3, .12))
    # Halle
    for f in range(0 if fern() else 4): a += innenwand(2 * hi, wh, tor if f == 2 else 0, th, 840 + f * 3).t(0, 0, -hi).r(0, f * 90, 0); a += sternendecke(hi, hi * H / h, wh, 860 + f, 46).r(0, f * 90, 0)
    if not fern(): a += hallenboden(hi, 2.0, (0, -4., 4.6), 5) + gang(tor, th, hi, h + 4., 870)
    # Schacht
    n = je(voll=56, pc=28, q=14); t = np.linspace(0, TAU, n + 1); y = np.linspace(-16, -.05, je(voll=17, pc=9, q=5)); gr = rng(6); W = np.array([[(np.sin(w) * r_, yy, np.cos(w) * r_) for w in t] for yy, r_ in zip(y, 4.62 + .12 * gr.uniform(-1, 1, len(y)))]); sk = STREIFEN['schicht'][3] / 5.4; m = _netz(W, 'schicht', '#d8a890', 0, np.repeat(np.linspace(.35, 1.0, len(y))[:, None], n + 1, 1), 1., lambda p: p * [-1, 0, -1]); m.U = uv('schicht', (t * 4.6 * sk)[None].repeat(len(y), 0).ravel(), ((y + 16) * sk)[:, None].repeat(n + 1, 1).ravel(), 0.); a += m.t(0, 0, -4) if not fern() else M()
    if not fern(): a += sum((brocken_(gr.uniform(.5, 1.1), 880 + i, OCKER, stoff='stein').t(np.sin(i * 2.4) * 3.7, -15.9, -4 + np.cos(i * 2.4) * 3.7) for i in range(je(voll=11, pc=8, q=4))), M()) + feld4((-4.8, -16.1, .8), (4.8, -16.1, .8), (4.8, -16.1, -8.8), (-4.8, -16.1, -8.8), 'sand', '#8a5a40', 4., 1)
    # Portalbau
    z0, z1 = h - 2., h + 4.; zm = (z0 + z1) / 2; D = z1 - z0; hp = 9.0
    for s in (-1, 1):
        x = s * (tor / 2 + 1.6); a += (quaderwand(3.2, hp, 10, 1.3, 900 + s, cm=ST).t(0, 0, 0)).t(x, 0, z1); a += quaderwand(D, hp, 10, 1.5, 903 + s, cm=OCKER, fein=.3, grob=True).r(0, s * 90, 0).t(s * (tor / 2 + 3.2), 0, zm); a += inschrift(.72, 4.8, 906 + s, None, HELLS, KARNEOL, .03, spalten=True).t(x + s * .95, 5.6, z1 + .10) if nah() else M()
        a += saeule(8.6, .58, 910 + s, 'papyrus').t(s * (tor / 2 + 2.1), .0, z1 + .95); a += block(1.8, .3, 1.8, 915 + s, HELLS, .02, 3, ohne='-y').t(s * (tor / 2 + 2.1), .12, z1 + .95)
        a += block(2.5, 1.3, 2.5, 920 + s, OCKER, .04, 5, ohne='-y').t(s * 8.2, .65, z1 + 2.5) + (inschrift(2.1, .5, 923 + s, 5, HELLS, LAPIS, .02).t(s * 8.2, .72, z1 + 3.785)); a += pharaofigur(5.9, GOLD, 925).t(s * 8.2, 1.3, z1 + 2.5)
        ob = als_netz(obelisk); a += ob.s_(10.9 / 9.0).t(s * 6.0, 0, z1 + 11.0)
        x_, zf = s * (tor / 2 + 4.2), z1 + 5.5; a += gefaess([(0, 0), (.50, 0), (.52, .10), (.22, .25), (.16, .75), (.22, 1.05), (.62, 1.32), (.98, 1.58), (.95, 1.70), (.80, 1.58), (0, 1.36)], GOLD, 36, [(.72, .12, LAPIS), (.45, .07, TUERKIS), (1.32, .18, 'gold')], 'metall', 1.).t(x_, 0, zf); feuer(a, (x_, 1.48, zf), .78, 1.7, 930 + s, funken=1)
        fahne(a, 1.5, 4.3, (s * (tor / 2 + 1.05), 8.35, z1 + .16), LAPIS if s < 0 else KARNEOL, 'auge' if s < 0 else 'skarab', 935 + s, fransen=False)
    a += quaderwand(tor, hp - th, 6, 1.4, 940, cm=ST).t(0, th, z1); a += block(tor + 1.0, .56, .40, 942, HELLS, .03, 0).t(0, th + .30, z1 + .10) + inschrift(tor + .6, .40, 943, 11, GOLD if S.art != 'q' else HELLS, LAPIS, .02, gold=S.art != 'q').t(0, th + .30, z1 + .33); a += sum((block(.36, th, .34, 945 + s, HELLS, .025, 1, ohne='-y').t(s * (tor / 2 + .18), th / 2, z1 + .10) for s in (-1, 1)), M())
    a += kranz(tor + 6.4, D, .95, .34).t(0, hp, zm)
    fe, so, fl, fr = fluegelsonne(7.2, 1.55, .14, n=13); a += (fe + fl + fr).t(0, 7.25, z1 + .06)
    st = so + sum((platte(np.array([(-.07, .62), (.07, .62), (0, .92)]), .05, .012 if S.art == 'voll' else 0, 'metall', GOLD, 1.).r(0, 0, k * 30) for k in range(12)), M()); a.teil(st.t(0, 7.25, z1 + .16), (0, 7.25, z1 + .25), dreht(1, (0, 0, 1)))
    # Prozessionsrampe
    nr = 12
    for i in range(nr):
        k = 3 if nah() else 1
        for j in range(k): w = (tor + 4) / k; a += block(w - .015, .36, 1.0 - .015, 950 + i * 5 + j, STEINE[(i * 2 + j) % 5], .02, 1, ohne='-y -z' if i else '-y', fein=.4, bahn=je(voll=.4, pc=1.02)).t((j - (k - 1) / 2) * w, .17, z1 + .5 + i)
    for s in (-1, 1): a += block(.34, .62, 12.0, 990 + s, OCKER, .03, 6, ohne='-y', bahn=je(voll=.4, pc=.63)).t(s * (tor / 2 + 2.12), .28, z1 + 6.0)
    # Bewegt: Goldspitze, Hallenfackeln
    s0 = h * (1 - 22 / 24) * 2; sp = dreh([(s0 * .7071 * 1.02, 0), (0, H - 22 * rh)], 4 / max(S.q, 1e-6), 'metall', '#ffd070', 1., hart=5, laengs=False).r(0, 45, 0).stoff('sonne') + (kugel(.62, seg(24, 12, 8), 'weiss', '#ffd070').stoff('sonne').t(0, H - 22 * rh + .9, 0)); a.teil(sp.t(0, 22 * rh, 0), (0, 38, 0), pulst(.04, 3))
    for i, (x, z, w) in enumerate(((13, -hi + .5, 0), (-13, -hi + .5, 0), (-hi + .5, -13, 90), (-hi + .5, 13, 90), (-13, hi - .5, 180), (13, hi - .5, 180), (hi - .5, 13, -90), (hi - .5, -13, -90))) if not fern() else (): fackel_innen(a, (x, 2.2, z), w, 960 + i)
    if nah():
        for s in (-1, 1): a += wehe(9, 1.8, 1.1, 970 + s).t(s * 17, -.04, h + .3) + wehe(11, 2.0, 1.3, 975 + s).r(0, 90, 0).t(s * (h + .4), -.04, s * 6)


@modell('PyramideKlein', 'Begehbare Pyramide', G, 'SG_PyramideKlein', stufen=2, ao=0.30, misch=.01, note='Gebaut für S = 24 m, mit S/24 skaliert: Halle bis 9,4 m mit Relieffries und Sternendecke, Portal mit Flügelsonne, vier Fackeln, glimmende Goldspitze')
def pyramide_klein(a):
    if not fern(): a.ausmisten = alles_behalten
    Sb = 24.; H = .62 * Sb; tor, hi, wh = 3., Sb / 2 - 2.6, 2.9; h = Sb / 2; th = 2 * H / 12; rh = H / 12; nn = norm(A(0, h / H, 1.)[None])[0]; al = np.degrees(np.arctan2(nn[1], nn[2])); auf = lambda y, d=0.: A(0, y, h - y * h / H) + nn * d
    for f in range(4):
        m = pyrwand(Sb, H, 12, 2.0, 700 + f, tor if f == 0 else 0, th, y1=10 * rh, f=.05, vor=.07); y = 4.5 * rh; b = 2 * h * (1 - y / H) - .3; m = m + ((inschrift(b, .78, 720 + f, int(b / .95), HELLS, LAPIS, .04) if S.art == 'voll' and f == 0 else fries(b, .78, 'gold')) + (sum((zier(b, .09, .10, GOLD).t(0, s * .44, 0) for s in (-1, 1)), M()) if nah() else M())).r(-al, 0, 0).t(*auf(y, .13)); a += m.r(0, f * 90, 0)
        a += rohr([(h, 0, h), (h / 6, 10 * rh, h / 6)], .20, seg(8, 5, 3), 'stein', HELLS, zu=False).r(0, f * 90, 0) if not fern() else M()
        if not fern(): a += innenwand(2 * hi, wh, tor if f == 2 else 0, th, 740 + f * 3).t(0, 0, -hi).r(0, f * 90, 0); a += sternendecke(hi, hi * H / h, wh, 760 + f, 22).r(0, f * 90, 0)
    if not fern(): a += hallenboden(hi, 1.88 if nah() else 3.76, None, 8) + gang(tor, th, hi, h + 1.6, 770)
    z1 = h + 1.6; D = 2.4; zm = h + .4; hp = 4.0
    for s in (-1, 1): x = s * (tor / 2 + .5); a += quaderwand(1.0, hp, 6, .9, 780 + s, cm=ST).t(x, 0, z1) + quaderwand(D, hp, 6, 1., 783 + s, cm=OCKER, fein=.3, grob=True).r(0, s * 90, 0).t(s * (tor / 2 + 1.), 0, zm); a += inschrift(.46, 2.3, 786 + s, None, HELLS, LAPIS, .02, spalten=True).t(x, 1.75, z1 + .05) if nah() else M()
    a += quaderwand(tor, hp - th, 2, .9, 790, cm=ST).t(0, th, z1) + (inschrift(tor + .2, .40, 791, 8, HELLS, KARNEOL, .02).t(0, th + .28, z1 + .06)); a += kranz(tor + 2., D, .52, .18).t(0, hp, zm)
    fe, so, fl, fr = fluegelsonne(3.0, .72, .07); a += (fe + fl + fr + so).t(0, 3.38, z1 + .05); a += block(tor + 1.6, .12, 1.0, 795, HELLS, .02, 3, ohne='-y').t(0, .05, z1 + .45)
    s0 = h / 6 * 2; sp = dreh([(s0 * .7071 * 1.03, 0), (0, 2 * rh)], 4 / max(S.q, 1e-6), 'metall', '#ffd070', 1., hart=5, laengs=False).r(0, 45, 0).stoff('sonne') + (kugel(.20, seg(20, 10, 6), 'weiss', '#ffd070').stoff('sonne').t(0, 2 * rh + .10, 0) if nah() else M()); a.teil(sp.t(0, 10 * rh, 0), (0, 13.99, 0), pulst(.05, 3))
    if not fern():
        for i, (x, z, w) in enumerate(((9., 4.7, -90), (9., -4.7, -90), (-4.7, -9., 0), (4.7, -9., 0), (-9., 0., 90))): fackel_innen(a, (x, 1.8, z), w, 796 + i)
    if nah():
        for s in (-1, 1): a += wehe(4.2, .9, .55, 750 + s).t(s * 6.8, -.03, h + .15) + wehe(4.6, 1.0, .6, 753 + s).r(0, 90, 0).t(s * (h + .2), -.03, s * 2.5)
