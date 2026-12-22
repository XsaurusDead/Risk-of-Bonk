"""Gemeinsame Dinge der kleinen Welten: Wolken, Bäume, Gras, Blumen, Tiere, Häuser, Laternen, Felsen."""
from kern import *
from rahmen import rahmen, kristall, stein, blatt, schnecke
ZR = np.random.default_rng(21)
z01 = lambda a=0., b=1.: float(ZR.uniform(a, b))


def himmel(s, stufen, rx=2.6, ry=1.6, rz=1.9):
    """stufen: [(Höhe, Farbe), …]"""
    ys = [a for a, _ in stufen]; C = np.array([lin(c) for _, c in stufen]); s.dazu(kuppel(lambda P: np.stack([np.interp(P[:, 1], ys, C[:, k]) for k in range(3)], 1), rx, ry, rz, n=40, m=26), art=HIMMEL)


def wolke(saat, k=1.0, unten='#8fa6cc', oben='#ffffff', breit=1.0, ziel=8000):
    r = np.random.default_rng(saat); t = Ton(.014)
    for j in range(18): u = (j - 8.5) / 8.5; q = r.uniform(.030, .062) * (1.15 - abs(u) * .7); t.ei((u * .26 * breit, q * .6 + r.uniform(-.004, .018) * (1 - abs(u)), r.uniform(-.03, .03)), (q * 1.1, q, q * .8))
    m = t.netz(.0075, ziel, lambda P: .007 * rausch(P, 45, saat, 2)); return faerbe(m.s_(k), lambda P, N, C: mix(unten, oben, stufe(N[:, 1] * .75 + .35 + .2 * N[:, 0], 0, 1)))
def wolkenzug(s, liste, weite=1.5):
    for i, (x, y, z, k, tempo, saat, *f) in enumerate(liste):
        d = 2 * weite / tempo; T = s.teil(f'Wolke{i}', (0, y, z), [('k', d, (x + weite) / (2 * weite), 0, [[0, -weite, 0, 0, 0, 0, 0, 1], [d, weite, 0, 0, 0, 0, 0, 1]])]); s.dazu(wolke(saat, k, *f).t(0, y, z), T)


def laub(r, unten, oben, saat=0, ziel=4000, form=(1, .85, 1), n=9, fein=None, blaetter=0):
    """Laubkrone aus Ballen mit gezupftem Rand, dazu einzelne Blätter."""
    q = np.random.default_rng(saat); t = Ton(r * .10)
    t.ei((0, 0, 0), V(*form) * r * .72)
    for i in range(n): a = i * 2.4 + q.uniform(-.3, .3); h = q.uniform(-.45, .75); w = np.sqrt(max(0, 1 - h * h)); k = q.uniform(.34, .5); t.ei(V(np.cos(a) * w * form[0], h * form[1], np.sin(a) * w * form[2]) * r * .72, r * k)
    m = t.netz(fein or r * .062, ziel, lambda P: r * (.075 * rausch(P, 9 / r, saat, 2) + .05 * np.abs(rausch(P, 22 / r, saat + 1, 1)))); m = faerbe(m, lambda P, N, C: mix(unten, oben, stufe(P[:, 1] / r * .5 + N[:, 1] * .45 + .15 * rausch(P, 16 / r, saat) + .25, 0, 1)))
    blaetter = int(blaetter * je(1, .35, .10))
    if blaetter:
        i = q.integers(0, len(m.P), blaetter); L = r * je(.11, .13, .17)
        for k in i: n_ = m.N[k]; x = np.cross(n_, q.normal(size=3)); x /= np.linalg.norm(x); y = np.cross(n_, x); p = m.P[k]; c = lin(oben) * q.uniform(.75, 1.3); Q = np.array([p - x * L, p - y * L * .5 + n_ * L * .5, p + x * L + n_ * L * .7, p + y * L * .5 + n_ * L * .5]); m = m + M(Q, np.tile(n_, (4, 1)), None, np.tile(c, (4, 1)), None, np.array([[0, 1, 2], [0, 2, 3]]))
    return m
def stamm(h, r, farbe='#6a4a30', aeste=4, saat=0, biege=.1):
    q = np.random.default_rng(saat); p = spline([(0, -.03, 0), (h * biege * .4, h * .35, 0), (-h * biege * .3, h * .7, 0), (h * biege * .2, h, 0)], 6); m = rohr(p, lambda t: r * (1.5 * np.exp(-t * 9) + 1 - .55 * t), 12, c=farbe)
    for i in range(5): a = i * 1.26; m += rohr(spline([(0, r * 1.2, 0), (np.cos(a) * r * 1.6, r * .3, np.sin(a) * r * 1.6), (np.cos(a) * r * 2.8, -r * .5, np.sin(a) * r * 2.8)], 4), lambda t: r * .55 * (1 - t) + .001, 7, c=farbe)
    for i in range(aeste): a = i * 2.4 + 1; y = h * (.5 + .4 * i / max(1, aeste)); e = V(np.cos(a) * h * .34, y + h * .30, np.sin(a) * h * .34); m += rohr(spline([(0, y, 0), (e[0] * .4, y + h * .10, e[2] * .4), e], 4), lambda t: r * .5 * (1 - .75 * t), 7, c=farbe)
    m.N = normalen(m.P, m.F, m.N); return faerbe(m, lambda P, N, C: C * (.75 + .5 * np.abs(np.sin(np.arctan2(P[:, 2], P[:, 0]) * 5 + 8 * rausch(P, 9 / h, saat))))[:, None])


def halme(n, saat=0, h=(.02, .045), breit=.03, unten='#2f6a34', oben='#9cc858', b=.0022):
    """Grasbüschel: gebogene Halme aus je drei Stücken; Gewicht im Wind nach Höhe."""
    n = max(4, round(n * je(1, .55, .3))); b = b * je(1, 1.25, 1.9); q = np.random.default_rng(saat); P, F, C, W = [], [], [], []
    for i in range(n):
        a = q.uniform(0, TAU); r = breit * q.random() ** .6; x, z = np.cos(a) * r, np.sin(a) * r * .6; hh = q.uniform(*h); k = V(x * .5 + q.uniform(-.3, .3) * hh, 0, q.uniform(-.1, .3) * hh); o = len(P); w = q.uniform(-.6, .6); d = V(np.cos(w), 0, np.sin(w)) * b
        for t in (0, .5, 1.0):
            m = V(x, 0, z) + V(0, hh * t, 0) + k * t * t
            for s in ((-1, 1) if t < 1 else (0,)): P.append(m + d * s * (1 - t * .5)); C.append(mix(unten, oben, V(t))[0] * q.uniform(.85, 1.15)); W.append(t)
        F += [[o, o + 1, o + 2], [o + 1, o + 3, o + 2], [o + 2, o + 3, o + 4]]
    P = np.array(P); F = np.array(F); m = M(P, np.tile([0, .8, .6], (len(P), 1)), None, np.array(C), None, F); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); m.F = np.where(fn[:, 2:] < 0, F[:, ::-1], F); return m, np.array(W)
def blume(h, farbe, mitte='#ffd84a', n=6, r=.010, saat=0):
    q = np.random.default_rng(saat); b = q.uniform(-.2, .2) * h; m = rohr(spline([(0, 0, 0), (b * .3, h * .5, 0), (b, h, .003)], 3), .0011, 5, c='#4a8a3a')
    for i in range(n): a = i / n * TAU; m += zwei(gitter(lambda u, v: np.stack([(u - .5) * r * .75 * np.sin(np.clip(v * .9 + .1, 0, 1) * np.pi) ** .7, v * r, .25 * r * np.sin(v * 2.4)], -1), 2, 3, farbe, um=False)).r(0, 0, np.degrees(a)).r(-35, 0, 0).t(b, h, .004)
    m += kugel((r * .34, r * .34, r * .26), (b, h, .006), mitte, 8, 5); return m
def streue(s, n, xb, zb, hoehe, was, wind=.4, w=.6, frei=None, saat=0, teil=0):
    q = np.random.default_rng(saat)
    for i in range(n):
        x, z = q.uniform(*xb), q.uniform(*zb)
        if frei and frei(x, z): continue
        m = was(i); m, W = m if isinstance(m, tuple) else (m, None); s.dazu(m.t(x, hoehe(x, z), z), teil, WIND, q.random(), wind if W is None else np.clip(W * wind, 0, 1), w=w)


def schaf(s, name, x, y, z, k=1.0, dreh_=0, saat=0, wolle='#f6efdf', gang=None, versatz=0.0):
    """Schaf: Wollknäuel, dunkler Kopf (eigenes Teil: grast, hebt den Kopf, kaut), Ohren, Beine."""
    q = np.random.default_rng(saat); t = Ton(.008); t.ei((0, .052, 0), (.050, .036, .036), wolle)
    for i in range(26): a = i * 2.39996; h = 1 - 2 * (i + .5) / 26; w = np.sqrt(1 - h * h); t.ei(V(np.cos(a) * w * .046, .054 + h * .032, np.sin(a) * w * .034), q.uniform(.013, .018), wolle)
    m = t.netz(.0036, 5000, lambda P: .0016 * rausch(P, 260, saat, 2)); m = faerbe(m, lambda P, N, C: C * mix('#b9a68c', '#ffffff', stufe(N[:, 1] + .4 * rausch(P, 150, 3), -.8, .6)))
    for lx, lz in ((.026, .018), (.026, -.018), (-.028, .018), (-.028, -.018)): m += rohr([(lx, .032, lz), (lx + .001, .014, lz), (lx, .004, lz)], lambda u: .0062 - .0018 * u, 8, c='#3a2e2a') + kugel((.0065, .0045, .0065), (lx + .001, .003, lz), '#1c1614', 8, 5)
    m += kugel((.010, .008, .008), (-.054, .058, 0), wolle, 8, 6); A = lambda q_: q_.s_(k).r(0, dreh_, 0).t(x, y, z); T0 = s.teil(name, (x, y, z), gang or []); s.dazu(A(m), T0, w=1.6)
    t = Ton(.005); t.ei((.060, .070, 0), (.013, .012, .011), '#3a2e2c').kap((.066, .066, 0), (.082, .058, 0), .0095, .0065, '#4a3c38').ei((.052, .078, 0), (.014, .011, .013), wolle); hd = t.netz(.0024, 1800)
    for z_ in (1, -1): hd += kugel((.004, .0035, .010), (.056, .073, z_ * .018), '#4a3a36', 8, 6) + kugel(.0024, (.070, .0715, z_ * .0085), '#f7f2e0', 8, 6) + kugel(.0014, (.0718, .0715, z_ * .0095), '#0c0808', 6, 4)
    nk = A(M(np.array([[.046, .066, 0.]]), np.zeros((1, 3)))).P[0]; c, si = np.cos(np.radians(dreh_)), np.sin(np.radians(dreh_)); f = lambda t_, w, j=0: [t_, 0, -.026 * k * max(0, -w) * 1.0, 0, si * w * 1.0 * 1, j, c * w, 1]
    KK = [f(0, -1.0), f(1.2, -.92), f(1.6, -1.02), f(2.0, -.92), f(2.4, -1.02), f(3.2, .12), f(5.5, .18, .3), f(6.4, .1, -.2), f(7.4, -1.0), f(9, -1.0)]; T = s.teil(name + 'Kopf', nk, [('k', 9, versatz, 1, KK)], T0); s.dazu(A(hd), T, w=2.4)


def vogel(k=1.0, farbe='#30303c', bauch='#f4f0e6'):
    """Schwalbe, Blick +x: Rumpf und Flügel (nach +z)."""
    t = Ton(.004).kette([(-.020, 0, 0), (0, .001, 0), (.014, .003, 0)], [.0035, .0068, .0055], farbe).ei((.002, -.003, 0), (.012, .005, .005), bauch); m = t.netz(.0016, 900) + rohr([(.018, .003, 0), (.024, .0015, 0)], lambda u: .0018 * (1 - u) + .0003, 6, c='#e8a030')
    for z in (1, -1): m += zwei(flach([(-.018, 0), (-.042, .007), (-.024, .0015)], farbe).r(90, 0, 0).s_(1, 1, z)) if z > 0 else zwei(flach([(-.018, 0), (-.042, -.007), (-.024, -.0015)], farbe).r(90, 0, 0))
    fl = zwei(gitter(lambda u, v: np.stack([.009 - .022 * v ** 1.4 - (.013 * (1 - v * .75)) * u, .003 + .005 * np.sin(v * 3), .003 + .046 * v], -1), 3, 7, farbe)); return m.s_(k), fl.s_(k)
def flieger(s, name, m, fl, bahn, hz, k=.7, w=2, ausschlag=0.0):
    """Tier mit zwei Schlagflügeln auf eine Bahn setzen (Netz blickt nach +x, Bahn um p)."""
    p, b = bahn; D = s.teil(name, p, b); q = lambda n: n.r(0, -90, 0).t(*p); s.dazu(q(m), D, w=w)
    for n, z in (('L', 1), ('R', -1)): T = s.teil(name + n, p, [('s', 5, k * z, hz, ausschlag)], D); s.dazu(q(fl if z > 0 else fl.sz()), T, w=w, beid=True)


def laterne(s, x, y, z, k=1.0, p=.3, teil=0, kette=0, farbe='#ffb648'):
    """Vierkantlaterne mit Kerze; hängt am oberen Punkt."""
    m = dreh([(0, 0), (.004, -.004), (.020, -.020), (.021, -.024), (0, -.024)], 8, c='#5a4630', g=.6) + dreh([(0, -.072), (.018, -.072), (.020, -.068), (.016, -.064), (0, -.064)], 8, c='#5a4630', g=.6) + ringrohr(.006, .0012, '#8a6a3a', 12, 5).t(0, .005, 0)
    for i in range(4): a = i * TAU / 4 + .785; m += stab((np.cos(a) * .017, -.066, np.sin(a) * .017), (np.cos(a) * .018, -.022, np.sin(a) * .018), .0014, '#8a6a3a', 5)
    if kette: m += stab((0, 0, 0), (0, kette, 0), .0012, '#3a3028', 5)
    s.dazu(m.s_(k, k, k).t(x, y, z), teil); s.dazu((kugel((.0115, .017, .0115), (0, -.044, 0), farbe, 10, 8)).s_(k).t(x, y, z), teil, GLUT, p, .55, w=2)


def fels(r, saat=0, farbe='#7c7a80', form=(1, .8, .9), ziel=2500, moos=None):
    t = Ton(r * .2); q = np.random.default_rng(saat); t.ei((0, 0, 0), V(*form) * r * .8, farbe)
    for i in range(6): t.ei(q.normal(size=3) * V(*form) * r * .35, V(*form) * r * q.uniform(.35, .6), farbe)
    m = t.netz(r * .055, ziel, lambda P: -r * .16 * knitter(P, 2.6 / r, saat) + r * .03 * rausch(P, 12 / r, saat + 2, 2)); return faerbe(m, lambda P, N, C: mix(C * (.72 + .5 * stufe(rausch(P, 5 / r, saat + 3), -.6, .6))[:, None], moos or farbe, stufe(N[:, 1], .45, .85) * (.8 if moos else 0)))


def balkenstueck(a, b, d, farbe='#6b4526', saat=0):
    """Grob behauener Balken mit leicht krummen Kanten."""
    a, b = V(*a), V(*b); n = 7; t = np.linspace(0, 1, n)[:, None]; q = np.random.default_rng(saat); p = a + (b - a) * t + q.normal(size=(n, 3)) * d * .05; e = d / 2; k = d * .14; form = np.array([[-e + k, -e], [e - k, -e], [e, -e + k], [e, e - k], [e - k, e], [-e + k, e], [-e, e - k], [-e, -e + k]]); return rohr(p, 1.0, quer=form, c=farbe, runde=False)


def rauchzug(s, x, y, z, n=7, farbe='#e6e2ea', r=.030, hoch=.45, teil=0, saat=0):
    for i in range(n): m = Ton(.01).ei((0, 0, 0), r * .7); q = np.random.default_rng(saat + i); [m.ei(q.normal(size=3) * r * .45, r * q.uniform(.45, .7)) for _ in range(5)]; k = m.netz(r * .13, 900).f(farbe); T = s.teil(f'Rauch{x:.2f}', (x, y, z), [('s', 0, 0, 1, 0)], teil) if False else teil; s.St.append(None); s.St.pop(); s.dazu(_versetzt(s, k, x, y, z), s._rauch, RAUCH, (i + .5) / n, min(1, hoch / 1.2), w=1.4)
def _versetzt(s, m, x, y, z):
    """Rauch und Funken rechnen im Shader um den Ursprung; ein festes Teil mit Versatz bringt sie an ihren Ort."""
    key = (round(x, 3), round(y, 3), round(z, 3)); d = s.__dict__.setdefault('_orte', {})
    if key not in d: d[key] = s.teil(f'Ort{len(d)}', (0, 0, 0), [('k', 1, 0, 0, [[0, x, y, z, 0, 0, 0, 1]])])
    s._rauch = d[key]; return m
def funken(s, x, y, z, n=12, farbe='#ffc860', r=.004, hoch=.2, teil=None, saat=0):
    q = np.random.default_rng(saat)
    if teil is None: _versetzt(s, None, x, y, z); teil = s._rauch
    for i in range(n): s.dazu(karo(r * q.uniform(.6, 1.2), farbe), teil, FUNKE, (i + .5) / n, min(1, hoch), w=2)


def klotz(b, h, t, farbe, seiten=True):
    """Schlichter Quader für die kleinen Fassungen: Vorderseite, Oberseite, bei seiten=True auch links und rechts. Mitte im Ursprung."""
    x, y, z = b / 2, h / 2, t / 2; Q = [([(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], (0, 0, 1)), ([(-x, y, z), (x, y, z), (x, y, -z), (-x, y, -z)], (0, 1, 0))]
    if seiten: Q += [([(x, -y, z), (x, -y, -z), (x, y, -z), (x, y, z)], (1, 0, 0)), ([(-x, -y, -z), (-x, -y, z), (-x, y, z), (-x, y, -z)], (-1, 0, 0))]
    n = len(Q); return M(np.array([p for q, _ in Q for p in q], float), np.array([nn for _, nn in Q for _ in range(4)], float), None, np.tile(lin(farbe), (4 * n, 1)), None, np.array([[4 * i + a, 4 * i + b_, 4 * i + c] for i in range(n) for a, b_, c in ((0, 1, 2), (0, 2, 3))]))
