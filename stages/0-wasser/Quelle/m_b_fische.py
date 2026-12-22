"""Koi, Fischlein, Eisfisch und Höhlenfisch: Schuppen, Strahlenflossen, Barteln. Kopf nach +Z, Mitte im Ursprung."""
from formen import *

X = [0, .015, .05, .11, .20, .32, .46, .60, .74, .87, .95, 1.0]
KOI = dict(Y=[-.008, -.006, -.002, .000, .000, .000, .002, .004, .006, .008, .008, .008], HW=[.012, .030, .050, .068, .084, .096, .096, .082, .058, .032, .018, .012], HO=[.010, .024, .044, .068, .096, .118, .116, .096, .070, .050, .046, .048], HU=[.012, .026, .044, .066, .090, .106, .104, .086, .062, .046, .044, .048])


def fisch(a, L, slot, prof=KOI, fl=('#ff6a2c', '#ffc8a8', '#ffffff', '#ffffff'), iris='#f0c04c', ns=36, na=30, schwanz=1.0, bart=True, rumpf=0.76, aug=0.0125, lap=1.0, relief=0.0011, augy=0.030, blind=False, strahl=1.0, klein=False):
    """Rumpf belegt vorn den Anteil rumpf der Länge, dahinter die Schwanzflosse. Alle Maße mal L."""
    k = rumpf; z0 = 0.5 - k / 2; f = lambda s: (0.5 - s * k) * L   # Lage z an der Stelle s
    ho, hu, hw, ym = (lambda s, q=q: linie(X, prof[q], np.clip(s, 0, 1)) * L for q in ('HO', 'HU', 'HW', 'Y'))
    def rel(s, w): h, saum = schuppen(s, w, ns, na); q = np.clip((s - 0.20) / 0.03, 0, 1); kiem = np.exp(-((s - (0.205 - 0.045 * (2 * np.clip(np.abs(w * 2 - 1), 0.15, 0.85) - 1) ** 2)) / 0.010) ** 2) * (np.abs(np.abs(w * 2 - 1) - 0.5) < 0.38); return L * (relief * 2.2 * (h - 0.6) * q * np.clip((1.02 - s) * 8, 0, 1) - 0.006 * kiem) if S.art == 'voll' else L * -0.005 * kiem * (S.art == 'pc')
    nz, ng = je(voll=176, pc=22 if klein else 34, q=10 if klein else 14), je(voll=84, pc=12 if klein else 22, q=6 if klein else 10); dicht = (lambda s: s ** 1.18) if S.art != 'q' else (lambda s: s ** 1.25); m = koerper(X, prof['Y'], prof['HW'], prof['HO'], prof['HU'], nz, ng, hautslot(*slot), 1.0, 2.15, dicht=dicht); m.P = m.P * L; m.P[:, 2] = (m.P[:, 2] - 0.5 * L) * k + 0.5 * L
    if S.art != 'q':   # Relief nach dem Strecken, damit die Schuppen überall gleich dick sind
        n = (nz + 1) * (ng + 1); s = dicht(np.repeat(np.linspace(0, 1, nz + 1), ng + 1)); w = np.tile(np.linspace(0, 1, ng + 1), nz + 1); N = normalen(m.P[:n], m.F[(m.F < n).all(1)]); m.P[:n] += N * rel(s, w)[:, None]; m.N[:n] = normalen(m.P[:n], m.F[(m.F < n).all(1)])
    else: n = (nz + 1) * (ng + 1); m.N[:n] = normalen(m.P[:n], m.F[(m.F < n).all(1)])
    a += m; C3 = list(fl); v3 = lambda x, y, z: np.stack(np.broadcast_arrays(x, y, z), -1).astype(float); R = lambda n: max(3, int(round(n * strahl)))
    # Rückenflosse: niedriger, langer Saum, vorn hoch
    s0, s1 = 0.36, 0.76; lr = lambda u: L * 0.105 * lap * np.clip(u * 9 + 0.35, 0, 1) * (1 - 0.62 * u) ; a += flosse(lambda u: v3(0 * u, ym(s0 + (s1 - s0) * u) + ho(s0 + (s1 - s0) * u) * 0.94, f(s0 + (s1 - s0) * u)), lambda u: v3(0 * u, 1.0, -0.55 - 0.5 * u), lr, R(17), C3, welle=0.05, seed=3, nv=(10, 3, 1), bieg=(0, -0.10, -0.16))
    # Schwanzflosse: gegabelt, mit weichen Zipfeln
    y1 = float(ym(np.array([1.0]))[0]); h1 = float(ho(np.array([1.0]))[0]); sl = lambda u: L * (1 - k) * 1.20 * schwanz * (0.60 + 0.44 * np.abs(2 * u - 1) ** 1.3 - 0.10 * np.abs(2 * u - 1) ** 8); a += flosse(lambda u: v3(0 * u, y1 + h1 * (1 - 2 * u) * 0.95, f(0.985) + 0 * u), lambda u: v3(0 * u, 0.86 * (1 - 2 * u), -1.0 + 0.25 * np.abs(1 - 2 * u)), sl, R(22), C3, welle=0.10, seed=4, nv=(18, 5, 1 if klein else 2), nu=(R(22) * 4, 14, 4 if klein else 6))
    # Brust-, Bauch- und Afterflosse
    for sg in (-1, 1):
        b0 = np.array([sg * float(hw(np.array([0.235]))[0]) * 0.80, float(ym(np.array([0.235]))[0]) - float(hu(np.array([0.235]))[0]) * 0.52, f(0.235)]); a += flosse(lambda u, b0=b0, sg=sg: b0 + v3(-sg * 0.012 * L * u, -0.010 * L * u, -0.030 * L * u), lambda u, sg=sg: v3(sg * (1.0 - 0.45 * u), -0.30 - 0.10 * u, -0.45 - 0.75 * u), lambda u: L * 0.165 * lap * (0.72 + 0.45 * np.sin(np.pi * np.clip(u * 0.9 + 0.12, 0, 1))) * (1 - 0.35 * u ** 3), R(13), C3, bieg=(0, -0.10, -0.12), welle=0.07, seed=5 + sg, nv=(12, 3, 1 if klein else 2), nu=(R(13) * 4, 7, 3))
        b1 = np.array([sg * float(hw(np.array([0.50]))[0]) * 0.55, float(ym(np.array([0.5]))[0]) - float(hu(np.array([0.5]))[0]) * 0.84, f(0.50)]); a += flosse(lambda u, b=b1, sg=sg: b + v3(-sg * 0.008 * L * u, 0 * u, -0.035 * L * u), lambda u, sg=sg: v3(sg * (0.55 - 0.25 * u), -0.62, -0.75 - 0.4 * u), lambda u: L * 0.105 * lap * (0.75 + 0.35 * np.sin(np.pi * np.clip(u * 0.85 + 0.15, 0, 1))), R(9), C3, welle=0.05, seed=8 + sg, nv=(9, 2, 1), nu=(R(9) * 4, 5, 2))
    a += flosse(lambda u: v3(0 * u, ym(0.76 + 0.11 * u) - hu(0.76 + 0.11 * u) * 0.92, f(0.76 + 0.11 * u)), lambda u: v3(0 * u, -1.0, -0.75 - 0.4 * u), lambda u: L * 0.095 * lap * (1 - 0.45 * u), R(8), C3, welle=0.05, seed=12, nv=(9, 2, 1), nu=(R(8) * 4, 5, 2))
    # Kopf: Augen, Maul, Barteln, Nasenlöcher
    se = 0.082
    if not blind:
        for sg in (-1, 1): a += auge((sg * float(hw(np.array([se]))[0]) * 0.90, float(ym(np.array([se]))[0]) + augy * L * 0.62, f(se)), aug * L, sg, iris)
    if S.art != 'q':
        w = np.linspace(-1, 1, je(voll=15, pc=7)); q = float(hw(np.array([0.012]))[0]); lippe = '#ffd8c0' if not blind else '#f0c0c8'
        for yy, r_ in ((0.0035, 0.0058), (-0.0075, 0.0050)): a += rohr(np.stack([w * q * 1.12, np.full_like(w, (yy - 0.008) * L), f(0.004 + 0.032 * w ** 2) + 0.002 * L], 1), lambda t, r_=r_: L * r_ * (0.45 + 0.55 * np.sin(np.pi * np.clip(t, 0.02, 0.98))), je(voll=10, pc=5) / S.q, 'weiss', lippe)
        for sg in (-1, 1): a += dreh([(0, 0.0008), (0.6, 0.2), (1.0, 0.0)], je(voll=10, pc=5) / S.q, 'weiss', '#5a3a34', hart=180).s_(0.0045 * L).r(-50, 0, -sg * 25).t(sg * q * 0.75, 0.0155 * L, f(0.034))
    if bart and S.art != 'q':
        for sg in (-1, 1):
            for l, y, z in ((0.062, -0.010, 0.022), (0.036, -0.004, 0.012)): x = sg * float(hw(np.array([z]))[0]) * 0.95; p = np.array([x, y * L, f(z)]); a += rohr(spline([p, p + np.array([sg * 0.45, -0.35, -0.10]) * l * L, p + np.array([sg * 0.75, -0.80, -0.55]) * l * L, p + np.array([sg * 0.70, -0.95, -1.05]) * l * L], je(voll=6, pc=2)), lambda t: L * 0.0042 * (1 - 0.8 * t), je(voll=9, pc=4) / S.q, 'weiss', C3[0] if not blind else '#f4d0d8', zu=False)
    a.schwimm = dict(L=L, amp=0.105, welle=1.15, breite=lambda t: L * 0); a.schwimm['breite'] = Breite(prof['HW'], L, k)
    return dict(f=f, ho=ho, hu=hu, hw=hw, ym=ym, k=k)


class Breite:
    """Halbe Breite an der Stelle t der Gesamtlänge (für die Brustflossen im Clip)."""
    def __init__(s, HW, L, k): s.HW, s.L, s.k = HW, L, k
    def __call__(s, t): return linie(X, s.HW, np.clip(np.asarray(t) / s.k, 0, 1)) * s.L * 1.02


GEM = dict(ao=0.025, boden=False)
modell('Koi_Rot', 'Koi, rot und weiß', 'Fische', None, note='Schwimmt: Welle läuft durch den Körper (Clip „Schwimmen“; im Spiel per Shader)', **GEM)(lambda a: fisch(a, 0.45, ('fisch1', 0)))
modell('Koi_Gold', 'Goldkoi', 'Fische', None, note='Schwimmt; goldene Netzschuppen', **GEM)(lambda a: fisch(a, 0.45, ('fisch1', 1), fl=('#f0980c', '#ffd040', '#fff4b8'), iris='#fff0a0', ns=34, na=28))
modell('Koi_Weiss', 'Tancho-Koi, weiß mit rotem Fleck', 'Fische', None, note='Schwimmt; schwarze Tuschflecken, roter Stirnfleck', **GEM)(lambda a: fisch(a, 0.45, ('fisch1', 2), fl=('#c8d8f0', '#f4faff', '#ffffff'), iris='#d8e4f4', schwanz=1.0))

KLEIN = dict(Y=[-.006, -.005, -.003, 0, 0, 0, .001, .003, .005, .006, .006, .006], HW=[.010, .024, .040, .052, .058, .060, .056, .046, .032, .018, .010, .007], HO=[.008, .020, .038, .058, .078, .094, .096, .080, .056, .038, .034, .036], HU=[.010, .024, .044, .068, .092, .106, .098, .076, .052, .036, .034, .036])
EIS = dict(Y=[.0, .0, .0, .002, .004, .004, .004, .004, .006, .008, .008, .008], HW=[.014, .034, .052, .062, .068, .068, .062, .050, .034, .020, .012, .008], HO=[.012, .028, .044, .058, .070, .078, .076, .064, .048, .036, .034, .036], HU=[.014, .032, .050, .064, .076, .080, .074, .060, .044, .034, .032, .036])
HOE = dict(Y=[-.004, -.003, .0, .002, .002, .002, .004, .006, .008, .008, .008, .008], HW=[.020, .046, .072, .090, .094, .086, .072, .056, .038, .022, .014, .009], HO=[.014, .034, .058, .080, .092, .092, .082, .066, .048, .036, .034, .036], HU=[.018, .042, .066, .084, .094, .090, .076, .058, .042, .034, .032, .036])


@modell('Fischlein', 'Silberfischlein', 'Fische', None, note='Schwimmt im Schwarm; silbern mit türkisem Streif', **GEM)
def fischlein(a): fisch(a, 0.12, ('fisch1', 3), KLEIN, ('#9cc8dc', '#e4f4ff', '#ffffff'), '#f4f8ff', 30, 20, bart=False, aug=0.021, lap=0.95, strahl=0.6, augy=0.022, klein=True)


@modell('Eisfisch', 'Eisfisch', 'Fische', None, note='Schwimmt unter dem Eis; blass, mit Reifkristallen an den Flossen', **GEM)
def eisfisch(a):
    d = fisch(a, 0.30, ('fisch2', 0), EIS, ('#8cc4e8', '#d8f2ff', '#ffffff'), '#a8ecff', 40, 30, bart=False, aug=0.017, lap=1.25, schwanz=1.0, augy=0.026); g = np.random.default_rng(5); L = 0.30; n = je(voll=30, pc=12, q=5)   # Rückenkamm aus Eiszacken
    for i, s in enumerate(np.linspace(0.13, 0.35, n)): h = L * (0.016 + 0.024 * np.sin(np.pi * (i + 0.5) / n)) * g.uniform(0.7, 1.2); s_ = np.array([s]); a += kristall(L * 0.0065, h * 1.9, je(voll=6, pc=4, q=3), 'atlas', '#d4f4ff').r(-28, 0, g.uniform(-14, 14)).t(0, float((d['ym'](s_) + d['ho'](s_))[0]) + h * 0.35, float(d['f'](s)))


@modell('Hoehlenfisch', 'Blinder Höhlenfisch', 'Fische', None, note='Schwimmt; blind, mit leuchtenden Flecken an den Seiten und langen Barteln', **GEM)
def hoehlenfisch(a):
    d = fisch(a, 0.18, ('fisch2', 1), HOE, ('#e8b0c4', '#fce4e8', '#fff8f4'), '#ffffff', 26, 22, aug=0.012, lap=1.2, blind=True, strahl=0.8); L = 0.18; n = je(voll=10, pc=8, q=5)
    for sg in (-1, 1):
        for i, s in enumerate(np.linspace(0.14, 0.90, n)):
            s_ = np.array([s]); w = np.radians(62 + 10 * np.sin(i * 1.7)); hw, ho, y = float(d['hw'](s_)[0]), float(d['ho'](s_)[0]), float(d['ym'](s_)[0]); o = norm(np.array([sg * np.sin(w) / hw, np.cos(w) / ho, 0.0])); p = np.array([sg * hw * np.sin(w) ** 0.93, y + ho * np.cos(w) ** 0.93, float(d['f'](s))]); r = L * (0.0125 if i % 2 == 0 else 0.0085) * (1.1 - 0.45 * s); q = dreh([(0, 0.40), (0.62, 0.28), (1.0, -0.15)] if S.art != 'q' else [(0, 0.35), (1.0, -0.1)], je(voll=12, pc=6, q=4) / max(S.q, 1e-6), 'weiss', '#8cfff0', hart=180, streu=0).s_(r); x = norm(np.cross(o, [0, 0, 1.0])); a += q.mat(np.stack([x, o, np.cross(x, o)], 1)).stoff('leucht').t(*p)
        s_ = np.array([0.085]); a += dreh([(0, 0.2), (0.7, 0.12), (1.0, -0.1)], je(voll=14, pc=7, q=5) / max(S.q, 1e-6), 'weiss', '#d8a0b4', hart=180).s_(L * 0.016).r(0, 0, -90 * sg).t(sg * float(d['hw'](s_)[0]) * 0.92, L * 0.018, float(d['f'](0.085)))   # überwachsenes Auge
    if S.art != 'q':   # Angel mit Leuchtperle auf der Stirn
        s_ = np.array([0.10]); p = np.array([0, float((d['ym'](s_) + d['ho'](s_))[0]) - 0.001, float(d['f'](0.10))]); A = spline([p, p + [0, L * 0.09, L * 0.03], p + [0, L * 0.12, L * 0.13], p + [0, L * 0.085, L * 0.18]], je(voll=8, pc=3)); a += rohr(A, lambda t: L * 0.0045 * (1 - 0.6 * t), je(voll=8, pc=4) / S.q, 'weiss', '#e8b0c4'); a += kugel(L * 0.018, je(voll=16, pc=8) / S.q, 'weiss', '#a8fff4').stoff('leucht').t(*A[-1])
