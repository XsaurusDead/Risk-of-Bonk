Q='/home/user/Risk-of-Bonk/stages/2-reifkrone/Quelle/'
def er(s,a,b):
    if s.count(a)!=1: print('ACHTUNG',s.count(a),a[:90])
    return s.replace(a,b)
p=Q+'m_eis.py'; s=open(p).read()
# --- Eisplatten aus einem Zellmuster
s=er(s,"# ---------------------------------------------------------------- große Eisformen\n",'''# ---------------------------------------------------------------- große Eisformen
def schollenmuster(R, n, seed, zack=0.10, dicht=0.0, ecken=72):
    """Kreisfläche in unregelmäßige Eisplatten geteilt: Liste von Umrissen (gegen den Uhrzeigersinn, x/z) und Liste der inneren Kanten.
    zack = seitlicher Versatz der Kantenmitten im Verhältnis zur Länge, dicht > 0 rückt die Platten zur Mitte hin zusammen."""
    from scipy.spatial import Voronoi
    from shapely.geometry import Polygon
    g = np.random.default_rng(seed); w, r = g.uniform(0, TAU, n), R * np.sqrt(g.uniform(0, 1, n)) ** (1 + dicht); K = np.c_[np.cos(w) * r, np.sin(w) * r]; aus = np.array([[np.cos(q), np.sin(q)] for q in np.linspace(0, TAU, 24, endpoint=False)]) * R * 4
    kreis = Polygon([(np.cos(q) * R, np.sin(q) * R) for q in np.linspace(0, TAU, ecken, endpoint=False)]); teil = lambda K: [kreis.intersection(Polygon(V.vertices[V.regions[V.point_region[i]]])) for V in [Voronoi(np.vstack([K, aus]))] for i in range(len(K))]
    for _ in range(1 if dicht else 2): Z = np.array([[t.centroid.x, t.centroid.y] for t in teil(K)]); K = Z * (0.6 if dicht else 1.0) + K * (0.4 if dicht else 0.0)
    mitte, innen, out = {}, {}, []; sch = lambda p: (round(float(p[0]), 4), round(float(p[1]), 4))
    for t in teil(K):
        if t.is_empty or t.area < 1e-4: continue
        E = np.array(t.exterior.coords)[:-1]; E = E if Polygon(E).exterior.is_ccw else E[::-1]; U = []
        for a, b in zip(E, np.roll(E, -1, 0)):
            U.append(a); rand = min(np.hypot(*a), np.hypot(*b)) > R * 0.985; l = np.hypot(*(b - a))
            if rand or l < 0.12 * R / n ** 0.5: continue
            k = tuple(sorted((sch(a), sch(b))))
            if k not in mitte: d = np.array([-(b - a)[1], (b - a)[0]]); mitte[k] = (a + b) / 2 + d * g.uniform(-zack, zack) + (b - a) * g.uniform(-0.12, 0.12)
            innen[k] = (np.array(k[0]), mitte[k], np.array(k[1])); U.append(mitte[k])
        out.append(np.array(U))
    return out, list(innen.values())


def eisplatten(L, farbe, seed, bahn=1.6, tief=0.0, ton=0.10):
    """Ebene Platten mit eigener, gedrehter Textur und eigenem Farbton: Fächer um die Mitte, dazwischen ein Ring für den Farbverlauf. farbe(P, Ton) -> Farben."""
    g = np.random.default_rng(seed); P, X, T, F = [], [], [], []; o = 0; hv = STREIFEN['eis'][3]
    for U in L:
        c = U.mean(0); w = g.uniform(0, TAU); t = g.uniform(-ton, ton); z = len(U); ringe = [U, c + (U - c) * 0.5] if S.art == 'voll' else [U]; V = np.vstack(ringe + [c[None]]); D = V - c; P.append(np.c_[V[:, 0], np.full(len(V), tief), V[:, 1]]); X.append(np.c_[D @ [np.cos(w), np.sin(w)] + g.uniform(0, 9), D @ [-np.sin(w), np.cos(w)] + (g.integers(9) * 2 + 41) * bahn]); T.append(np.full(len(V), t)); m = o + len(V) - 1
        for r in range(len(ringe) - 1): F += [q for i in range(z) for q in ((o + i, o + z + i, o + (i + 1) % z), (o + (i + 1) % z, o + z + i, o + z + (i + 1) % z))]
        i0 = o + (len(ringe) - 1) * z; F += [(i0 + i, m, i0 + (i + 1) % z) for i in range(z)]; o += len(V)
    P, X, T, F = np.concatenate(P), np.concatenate(X), np.concatenate(T), np.array(F); return M(P, np.tile([0., 1, 0], (len(P), 1)), uv('eis', X[:, 0], X[:, 1], 0, hv / bahn), np.clip(farbe(P, T), 0, 1), None, F).stoff('eis')


''')
# --- Klippe: Simse mit Schnee und Zapfen statt frei hängender Reihen
s=er(s,"    for i, q in enumerate(x[::2]): a += zapfenreihe((q - 0.5, H(q) - 0.35, 0.05), (q + 0.5, H(q) - 0.35, 0.05), 7, (0.2, 1.0), 0.055, 1670 + i)\n",
'''    for i, q in enumerate(np.linspace(-4.1, 5.0, je(voll=9, pc=8, q=5))):   # Eissimse in wechselnder Höhe, darunter die Zapfen
        y = H(q) * g.uniform(0.44, 0.74); b = g.uniform(0.55, 0.95); a += eisblock((b, 0.20, 0.62), 1690 + i, (('#9ad4ee', '#66b0da'), ('#b4e2f4', '#7cc0e2'))[i % 2], sn=0.35, n=9, dick=0.16, g=(1, 1, 2)).r(g.uniform(2, 8), g.uniform(-14, 14), g.uniform(-7, 7)).t(q, y, -0.02); a += zapfenreihe((q - b * 0.86, y - 0.10, 0.36), (q + b * 0.86, y - 0.10, 0.36), je(voll=11, pc=11, q=9), (0.15, 0.95), 0.055, 1670 + i)
''')
# --- Bögen: durchgehende Schneedecke
i=s.index("        if schnee and 0.10 < t < 0.90"); j=s.index("\n",i)+1
s=s[:i]+'''    if not schnee: return
    V = np.linspace(0.17, 0.83, je(voll=13, pc=9, q=7, pcf=5, qf=4)); A = np.array([L(u) for u in V]); D = np.array([L(u + 0.02) for u in V]) - np.array([L(u - 0.02) for u in V]); D /= np.linalg.norm(D, axis=1, keepdims=True); A = A + np.c_[-D[:, 1], D[:, 0]] * r * 0.76; b = tiefe * 0.80
    a += schneelauf(np.c_[A, z0 + 0.10 * np.sin(np.arange(len(A)) * 2.1 + seed)], b, 0.42, seed * 5, 4, 0.16, 0.16)   # Schnee liegt als eine Decke über dem Scheitel, an den Flanken läuft er aus
    if S.art in ('voll', 'pc'): a += schneestreu([(L(u)[0] * 1.10, L(u)[1] + r * 0.55, z0 + g.uniform(-0.4, 0.4) * tiefe) for u in (0.10, 0.135, 0.865, 0.90)], halb * 0.62, seed + 3, 0.30)
'''+s[j:]
s=er(s,"    a += druse([(-3.15, 1.5, 0.16, 1.1, 10), (-3.4, 1.1, 0.10, 0.7, 20), (3.10, 1.6, 0.15, 0.95, 10), (3.35, 1.25, 0.10, 0.6, 22)], seed=1739)\n",
'''    for s_, z in ((-1, 1.45), (1, 1.60), (-1, -1.0), (1, -0.8)): a += druse([(0, 0, 0.17, 1.35, 0), (0.24 * -s_, 0.10, 0.11, 0.85, 16), (0.05, 0.28, 0.10, 0.65, 20), (0.10 * s_, -0.26, 0.09, 0.55, 20)], seed=int(1739 + s_ * 3 + z * 10)).t(s_ * 3.50, -0.32, z)
''')
# --- Brücke: Zapfen folgen der Wölbung
s=er(s,"    a += zapfenreihe((-5.7, 0.12, 1.35), (5.7, 0.12, 1.35), 30, (0.4, 2.2), 0.085, 1851); a += zapfenreihe((-5.7, 0.12, -1.35), (5.7, 0.12, -1.35), 30, (0.4, 2.2), 0.085, 1852); a += zapfenreihe((-4.8, 0.35, 0), (4.8, 0.35, 0), 18, (0.5, 2.5), 0.10, 1853)",
"    for z, n_, l in ((1.42, 32, 1.9), (-1.42, 32, 1.9), (0.45, 13, 2.3), (-0.5, 13, 2.3)): a += zapfenreihe((-5.7, -0.02, z), (5.7, -0.02, z), n_, (0.25, l), 0.085, int(1851 + z * 10), durch=-0.60)")
s=er(s,"rundhaube(1.02, 0.07, 1602, 0.05, 0.02, 30, 5, oval=0.72).t(0.05, 0.10, 0)","rundhaube(0.90, 0.08, 1602, 0.05, 0.09, 30, 5, oval=0.70).t(0.05, 0.085, 0)")
# --- Geysir: Krone aus fallenden Bögen
s=er(s,"    for i in range(je(voll=26, pc=14, q=7)): w = g.uniform(0, TAU); h = g.uniform(1.8, 5.5)",'''    for i in range(je(voll=15, pc=10, q=5)):   # Wasserbögen, die oben auseinanderfallen
        w = i * 2.4 + g.uniform(-0.3, 0.3); h = g.uniform(2.6, 4.9); v = g.uniform(0.55, 1.05); t = np.linspace(0, 1, je(voll=11, pc=6, q=4)); y = h + 0.55 * np.sin(np.pi * np.minimum(1, t * 1.6)) - 1.9 * t ** 2.2; B = np.c_[np.cos(w) * (0.05 + v * t), y, np.sin(w) * (0.05 + v * t)]
        m = rohr(B, lambda q: 0.062 * (0.35 + 0.9 * np.sin(np.pi * min(1, q * 1.15 + 0.12)) ** 0.8) * (1 - 0.55 * q), je(voll=9, pc=6, q=4) / max(S.q, 1e-6), 'eis', None, zu=False); m.C = rampe(['#ffffff', '#d8fbff', '#8ce4f0'], np.clip((h + 0.5 - m.P[:, 1]) / 2.4, 0, 1)); F = F + m.stoff('aqua')
    for i in range(je(voll=26, pc=14, q=7)): w = g.uniform(0, TAU); h = g.uniform(1.8, 5.5)''')
# --- Dünneis aus Schollen
i=s.index("    g = np.random.default_rng(1611); n = 15; fu = 0.013"); j=s.index("    a += schneestreu([(np.cos(q) * 1.55",i)
s=s[:i]+'''    g = np.random.default_rng(1611); L, _ = schollenmuster(1.88, je(voll=34, pc=30, q=20), 1614, 0.09, 0.75, 40)
    from shapely.geometry import Polygon
    for U in L:
        q = Polygon(U).buffer(-0.012, join_style=2, mitre_limit=2)
        if q.is_empty or q.geom_type != 'Polygon' or q.area < 0.004: continue
        Q = np.array(q.exterior.coords)[:-1]; c = Q.mean(0); m = platte(Q - c, 0.055, 0.012, 'eis', ['#bfe6f8', '#a4d6f0', '#d4f0fc', '#8cc8ea'][int(g.integers(4))], hart=30, unten=False, skal=0.5).r(-90, 0, 0); r_ = np.hypot(m.P[:, 0] + c[0], m.P[:, 2] - c[1])[:, None] / 1.9; m.C = np.clip(m.C * (0.72 + 0.46 * r_), 0, 1); a += m.r(g.uniform(-0.9, 0.9), 0, g.uniform(-0.9, 0.9)).t(c[0], -0.03 + g.uniform(-0.006, 0.010), -c[1]).stoff('eis')
'''+s[j:]
open(p,'w').write(s)
p=Q+'m_tiefen.py'; s=open(p).read()
s=er(s,"from m_eis import HB, KLAR, eisring, putz_, eisblock, mischstoff, klotz","from m_eis import HB, KLAR, eisring, putz_, eisblock, mischstoff, klotz, schollenmuster, eisplatten")
i=s.index("    g = np.random.default_rng(1951); nr, nt"); j=s.index("    k = je(voll=120, pc=64, q=32); th = np.linspace(0, TAU, k + 1); W_ =",i)
s=s[:i]+'''    g = np.random.default_rng(1951); R0 = 10.2; L, K = schollenmuster(R0, je(voll=62, pc=62, q=40), 1954, 0.12, 0, je(voll=96, pc=56, q=32)); ST_ = ['#25609a', '#3f8cc2', '#7cc0e2', '#c4e6f6', '#f2fafe']
    a += eisplatten(L, lambda P, T: rampe(ST_, np.clip(0.20 + 0.62 * (np.hypot(P[:, 0], P[:, 2]) / R0) ** 3.2 + 0.20 * rauschen(P, 0.45, 1952, 3) + T, 0, 1)), 1955, je(voll=1.5, pc=1.7, q=2.4), 0.0, 0.075)
    # Risse: lange Züge entlang der Plattenkanten, mit Schnee gefüllt; der Rest der Kanten bleibt eine feine Naht
    knoten = {}; sch = lambda p: (round(float(p[0]), 3), round(float(p[1]), 3)); frei = set(range(len(K)))
    for i, e in enumerate(K): knoten.setdefault(sch(e[0]), []).append(i); knoten.setdefault(sch(e[2]), []).append(i)
    for i in range(je(voll=17, pc=15, q=9)):
        if not frei: break
        i0 = sorted(frei)[int(g.integers(len(frei)))]; Z = list(K[i0]); frei.discard(i0)
        for _ in range(int(g.integers(2, 8))):
            d = Z[-1] - Z[-3]; kand = [(q, K[q] if sch(K[q][0]) == sch(Z[-1]) else K[q][::-1]) for q in knoten.get(sch(Z[-1]), []) if q in frei]
            if not kand: break
            q, n_ = max(kand, key=lambda z: (z[1][2] - z[1][0]) @ d / (np.linalg.norm(z[1][2] - z[1][0]) * np.linalg.norm(d))); Z += list(n_[1:]); frei.discard(q)
        Z = np.array(Z); b = g.uniform(0.030, 0.085); wl = g.uniform(0, 9); a += rohr(np.c_[Z[:, 0], np.full(len(Z), 0.004), Z[:, 1]], lambda t: (1 - 0.72 * np.abs(2 * t - 1) ** 1.5) * (0.85 + 0.25 * np.sin(t * 17 + wl)), quer=np.array([[b, 0], [0, 0.010], [-b, 0]]), stoff='schnee', c='#f4fbff', up=(0, 1, 0), zu=False, runde=False)
    for i in range(je(voll=34, pc=18, q=8)):   # Haarrisse
        w, q = g.uniform(0, TAU), R0 * g.uniform(0.05, 0.85); p = np.array([np.cos(w) * q, np.sin(w) * q]); d = g.uniform(0, TAU); Z = [p]
        for _ in range(4): d += g.normal(0, 0.5); p = p + np.array([np.cos(d), np.sin(d)]) * g.uniform(0.15, 0.5); Z.append(p)
        Z = np.array(Z); b = g.uniform(0.008, 0.016); a += rohr(np.c_[Z[:, 0], np.full(5, 0.005), Z[:, 1]], lambda t: 1.05 - t, quer=np.array([[b, 0], [0, 0.004], [-b, 0]]), stoff='schnee', c='#e4f4fc', up=(0, 1, 0), zu=False, runde=False)
    for i in range(je(voll=12, pc=10, q=6)): w, q = g.uniform(0, TAU), R0 * g.uniform(0.35, 0.90); a += rundhaube(g.uniform(0.35, 0.9), 0.035, 1935 + i, 0.02, 0.01, 20, 3, oval=g.uniform(0.35, 0.6)).r(0, g.uniform(-25, 25), 0).t(np.cos(w) * q, 0.0, np.sin(w) * q)
'''+s[j:]
s=er(s,"s = np.clip((N[:, 1] - 0.50 + 0.22 * r2.ravel() + 0.010 * (Q[:, 1] - 16)) * 4, 0, 1)[:, None]","s = np.clip((N[:, 1] - 0.27 + 0.20 * r2.ravel() + 0.013 * (Q[:, 1] - 11)) * 4.5, 0, 1)[:, None]")
s=er(s,"je(voll=18, pc=10, q=7) / max(S.q, 1e-6), 'weiss', '#ffffff', sy=0.86)","je(voll=18, pc=12, q=10) / max(S.q, 1e-6), 'weiss', '#ffffff', sy=0.86)")
open(p,'w').write(s)
