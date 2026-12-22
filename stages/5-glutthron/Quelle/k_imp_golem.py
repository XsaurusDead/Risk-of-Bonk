"""Gegner Paket A: Magmagolem (MagmaBrute). Echte Bruchsteine (Schnitt von Ebenen) sitzen lose auf einem Leib aus Magma; in den Fugen glüht es.
Säulenbasalt auf den Schultern, pulsierender Kern in einem Ring aus schwarzem Eisen und Gold, schwebende Splitter."""
from k_imp import *
from numba import njit, prange
from natur import fib


@njit(parallel=True, fastmath=True, cache=True)
def _felsen(P, C, R, E, A, k):
    """Abstand jedes Punkts zu jedem Stein (weicher Schnitt von Ebenen)."""
    o = np.empty((len(P), len(C)), np.float32)
    for i in prange(len(P)):
        for j in range(len(C)):
            x, y, z = P[i, 0] - C[j, 0], P[i, 1] - C[j, 1], P[i, 2] - C[j, 2]; l = np.sqrt(x * x + y * y + z * z)
            if l > R[j] + .25: o[i, j] = l - R[j]; continue
            d = -1e9
            for q in range(A[j]): e = x * E[j, q, 0] + y * E[j, q, 1] + z * E[j, q, 2] - E[j, q, 3]; h = max(k - abs(d - e), 0.0) / k; d = max(d, e) + h * h * k * 0.25
            o[i, j] = d
    return o


@njit(parallel=True, fastmath=True, cache=True)
def _kante(P, C, E, A, J):
    """Abstand zur nächsten Kante auf dem Stein J: Unterschied der beiden vordersten Ebenen; dazu eine Kennzahl der Fläche."""
    o = np.empty((len(P), 2))
    for i in prange(len(P)):
        j = J[i]; a, b, m = -1e9, -1e9, 0
        for q in range(A[j]):
            e = (P[i, 0] - C[j, 0]) * E[j, q, 0] + (P[i, 1] - C[j, 1]) * E[j, q, 1] + (P[i, 2] - C[j, 2]) * E[j, q, 2] - E[j, q, 3]
            if e > a: b = a; a = e; m = q
            elif e > b: b = e
        o[i, 0] = a - b; o[i, 1] = (np.sin(j * 12.9898 + m * 78.233) * 43758.5453) % 1.0
    return o


class Fels(Gruppe):
    """Gruppe aus Bruchsteinen; jeder Stein hängt starr an einem Knochen."""
    def __init__(g, name, k=.016, **q): super().__init__(name, 'stein', **q); g.steine = []; g.rund = k
    def fels(g, kn, p, h, c, dreh=None, seed=1, ecken=13, schief=.22, flach=None):
        z = np.random.default_rng(seed); h = a3(h); ecken = max(6, int(ecken * .68)); N = np.concatenate([np.eye(3), -np.eye(3), fib(ecken, z.uniform(0, TAU)) + z.normal(0, .28, (ecken, 3))]); N[:6] += z.normal(0, schief * .5, (6, 3)); N = norm(N); d = np.r_[np.r_[h, h] * z.uniform(.90, 1.0, 6), np.linalg.norm(N[6:] * h, axis=1) * z.uniform(.84, 1.03, ecken)]; D = WE.rotm(*dreh) if dreh is not None else np.eye(3); N = N @ D.T
        if flach is not None: N = np.concatenate([N, [[0, -1, 0]]]); d = np.r_[d, p[1] - flach]
        g.steine.append((a3(p), N, d)); g.ei(kn, p, h * 1.04, c, dreh); return g
    def fertig(g):
        super().fertig(); n = max(len(d) for _, _, d in g.steine); g.C = np.array([p for p, _, _ in g.steine]); g.A = np.array([len(d) for _, _, d in g.steine]); g.E = np.zeros((len(g.steine), n, 4)); g.R = np.array([np.linalg.norm(q[26:29]) for q in g.Qa])
        for i, (_, N, d) in enumerate(g.steine): g.E[i, :len(d), :3] = N; g.E[i, :len(d), 3] = d
        return g
    def einfluss(g, P, D=None): return _felsen(np.asarray(P, float), g.C, g.R, g.E, g.A, g.rund) if D is None else D
    def f(g, P):
        D = np.partition(g.einfluss(P), 1, axis=1)[:, :2].astype(float); k = .007; h = np.maximum(k - np.abs(D[:, 0] - D[:, 1]), 0) / k; return D[:, 0] - h * h * k * .25
    def gewichte(g, P, weich, D=None): return super().gewichte(P, weich * .06, D)
    def naechste(g, P): D = g.einfluss(P); J = D.argmin(1); E = np.partition(D, 1, axis=1)[:, 1] if D.shape[1] > 1 else D[:, 0] + 9; return J, E, _kante(np.asarray(P, float), g.C, g.E, g.A, J)


class Steinwesen(Glutwesen):
    def fels(s, name, **k): s.gruppen[name] = Fels(name, **{'k': .016, **k}); s.haut = s.haut or name; return s.gruppen[name]
    def netz(s):
        """Kanten der Bruchflächen auftrennen, damit jede Fläche ihre eigene Normale behält."""
        import fast_simplification as fs; alt = fs.simplify
        def zwei(v, f, target_reduction, agg):
            z = len(f) * (1 - target_reduction); v, f = alt(v, f, target_reduction=target_reduction, agg=agg); return alt(v, f, target_reduction=1 - z / len(f), agg=6) if len(f) > 1.1 * z else (v, f)
        fs.simplify = zwei
        try: super().netz()
        finally: fs.simplify = alt
        V, N, U, C = [s.V], [s.N], [s.U], [s.C]; off = len(s.V)
        for gi, g in enumerate(s.gl):
            if not isinstance(g, Fels): continue
            m = np.where(s.FG == gi)[0]; F = s.F[m]; X = s.V[F]; mi = X.mean(1, keepdims=True); Q = (X * .62 + mi * .38).reshape(-1, 3); n = g.drauf(Q, .0025 * s.gr, 2)[1]; key = np.c_[F.reshape(-1), np.round(n * 5).astype(np.int64)]; _, i, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); v = F.reshape(-1)[i]; nn = np.zeros((len(i), 3)); np.add.at(nn, inv, n); V.append(s.V[v]); N.append(norm(nn)); U.append(s.U[v]); C.append(s.C[v]); s.F[m] = inv.reshape(-1, 3) + off; off += len(i)
        s.V, s.N, s.U, s.C = map(np.concatenate, (V, N, U, C)); us, inv = np.unique(s.F, return_inverse=True); s.V, s.N, s.U, s.C = s.V[us], s.N[us], s.U[us], s.C[us]; s.F = inv.reshape(-1, 3)


    def abwickeln(s):
        """Wie in der Werkstatt, aber mit größeren Inseln über die Bruchkanten hinweg: weniger Nähte, dadurch lässt sich die Quest-Fassung schlank machen."""
        import xatlas; at = xatlas.Atlas(); at.add_mesh((s._warp(s.V) / s.gr).astype(np.float32), s.F.astype(np.uint32), s.N.astype(np.float32)); co = xatlas.ChartOptions(); co.max_iterations = 3; co.normal_seam_weight = 0.0; co.normal_deviation_weight = 1.0; co.max_cost = 9.0; po = xatlas.PackOptions(); po.resolution = 1024; po.padding = 3; po.bilinear = True; po.create_image = False; po.bruteForce = False; at.generate(co, po)
        if at.atlas_count > 1: po.resolution = 0; po.texels_per_unit = 0; at.generate(co, po)
        vm, idx, uv = at[0]; s.vm = vm.astype(np.int64); s.UV = np.clip(uv.astype(float), 0, 1); s.F = idx.astype(np.int64); s.V, s.N, s.U, s.C = s.V[s.vm], s.N[s.vm], s.U[s.vm], s.C[s.vm]; s.istsdf = s.vm < s.nsdf; s.zeit['uv'] = at.chart_count


def basaltsaeule(w, kn, p, achse, h, r, seed, c='#4a4247', heiss_=.8, n=6):
    """Sechskantige Säule mit gefaster Oberkante; oben glüht der Kern, an den Kanten springt sie."""
    g_ = np.random.default_rng(seed); a = norm(a3(achse)); x = norm(np.cross([.1, .2, 1], a)); Q = np.stack([x, np.cross(a, x), a], 1); t = np.arange(n) * TAU / n + g_.uniform(0, 1); fo = np.stack([cos(t), sin(t)], 1) * r * g_.uniform(.90, 1.10, n)[:, None]; m = platte(fo, h, r * .16, 'basalt', c, kante=.6).mat(Q).t(*p); p = a3(p)
    def teile_(P): d = P - p; y = d @ a; return y / h, np.linalg.norm(d - y[:, None] * a, axis=1) / r
    def mal(P, N, C): y, q = teile_(P); o = maske(N @ a, .55, .9); ri = riss(P, 11, seed, .16); C = C * (.72 + .5 * maske(y, .2, 1.0))[:, None]; return heiss(C, np.maximum(o * maske(q, .80, .30) * heiss_ * (.75 + .4 * S3.nz(P, 24, 4, 2)), np.maximum(ri * .9, .55 * maske(y, .16, .0))))
    def gl(P, N, C): y, q = teile_(P); o = maske(N @ a, .55, .9); return glow(np.maximum(o * maske(q, .80, .30) * heiss_ * (.75 + .4 * S3.nz(P, 24, 4, 2)), np.maximum(riss(P, 11, seed, .16) * .9, .50 * maske(y, .16, .0))))
    w.teil(m, kn, mal, gl, rund=False)


@wesen('MagmaBrute', 'Magmagolem')
def golem():
    w = Steinwesen('MagmaBrute', 'Magmagolem', f'{ALT}/MagmaBrute.json', 2.3, (11800, 3900), 1024, 2, .020, q=.62); w.basis = 16500; B1, B2, B3, B4 = '#443b42', '#332c33', '#54484c', '#282227'; r = S.rng
    w.knochen('Kiefer', 'Head', (0, 1.525, .190)); w.knochen('Kern', 'Body', (0, 1.105, .300)); [w.knochen(f'Finger{s}', f'Elbow{s}', (s * .985, .530, .380)) for s in (1, -1)]; [w.knochen(f'Schulter{s}', 'Body', (s * .581, 1.438, 0)) for s in (1, -1)]; [w.knochen(f'Saeulen{s}', f'Schulter{s}', (s * .700, 1.600, -.040), (320, 13, 0)) for s in (1, -1)]; [w.knochen(f'Schwebe{i}', 'Body', q) for i, q in ((1, (.400, 1.930, -.235)), (-1, (-.415, 1.900, -.230)), (0, (.03, 2.045, -.265)))]
    w.spitze = {'Saeulen1': V3(.10, .30, 0), 'Saeulen-1': V3(-.10, .30, 0)}
    m = w.g('magma', 'stein', k=.06, anteil=.55, vox=.021, saum=.2); f = Fels('alle', saum=.04); FG_ = [w.fels(n, anteil=a, vox=.0150, saum=.04, amp=1.0) for n, a in (('rumpf', .62), ('glied', .62), ('arm', .26))]; w.haut = 'magma'; LA = '#8a2408'
    # Leib aus Magma
    m.kette('Body', [(0, .740, .0, .215), (0, .960, .0, .270), (0, 1.300, .0, .345), (0, 1.450, -.01, .30)], LA, sx=1.10, sy=.74); m.kette(['Body', 'Head'], [(0, 1.42, .05, .20), (0, 1.52, .11, .165), (0, 1.66, .15, .175)], LA)
    for s in (1, -1):
        A, E, L, K, F = (w.P[f'{q}{s}'] for q in ('Arm', 'Elbow', 'Leg', 'Knee', 'Foot')); H = V3(s * .930, .620, .370); m.kette([f'Schulter{s}', f'Arm{s}'], [(s * .42, 1.43, 0, .20), (*A, .20), (*E, .135)], LA); m.kette(f'Elbow{s}', [(*E, .140), (*(E * .5 + H * .5), .165), (*H, .175)], LA); m.kette(f'Finger{s}', [(s * .985, .53, .22, .06), (s * .985, .50, .54, .06)], LA, k=.03); m.kette([f'Leg{s}', f'Knee{s}'], [(*(L + V3(0, .02, 0)), .150), (*K, .120), (*(F + V3(0, .02, 0)), .115)], LA); m.kette(f'Foot{s}', [(*F, .10), (F[0], .10, .18, .07)], LA)
    # Benachbarte Glieder liegen in getrennten Netzen (FG_), damit sich beim Ausholen keine Haut zwischen starren Steinen spannt; f kennt alle Steine und malt die Fugen
    # Rumpf: Brustplatten, Rippen, Bauch, Buckel, Becken; in der Mitte bleibt das Loch für den Kern
    vor = lambda kn, p: (p[0], p[1], p[2] + (.12 * float(np.clip((1.02 - p[1]) / .36, 0, 1)) if kn[:5] in ('Elbow', 'Finge') else 0))   # Unterarme und Fäuste hängen leicht nach vorn wie beim alten Golem
    fl = lambda kn, p, h, c, d=None, sd=1, e=13, **k: [g.fels(kn, vor(kn, p), h, c, d, sd, e, **k) for g in (f, FG_[dict(Schul=1, Elbow=1, Leg1=1, Head=1, Arm1=2, Foot1=2, Kiefe=2).get(kn.replace('-', '')[:5], 0)])]
    fl('Body', (0, 1.500, -.150), (.345, .235, .215), B2, (-14, 0, 0), 3, 16); fl('Body', (0, 1.190, -.215), (.215, .170, .145), B1, (6, 0, 0), 5); fl('Body', (0, .930, -.190), (.215, .130, .125), B4, (8, 0, 0), 7); fl('Body', (0, .725, .015), (.245, .115, .190), B2, None, 9); fl('Body', (0, 1.420, .235), (.080, .120, .090), B4, (-10, 0, 0), 12)
    for s in (1, -1):
        q = 0 if s > 0 else 40; fl('Body', (s * .262, 1.390, .165), (.215, .185, .185), B3 if s > 0 else B1, (-8, s * 16, s * -10), 11 + q, 15); fl('Body', (s * .335, 1.120, .100), (.150, .125, .205), B1, (0, s * 10, s * 10), 13 + q); fl('Body', (s * .300, .925, .095), (.135, .105, .180), B2, (0, s * 12, s * 6), 15 + q); fl('Body', (s * .118, .850, .235), (.112, .092, .085), B3, (0, s * 10, s * 6), 17 + q, 11); fl('Body', (s * .105, .700, .205), (.098, .080, .075), B1, (0, 0, s * -6), 19 + q, 11); fl('Body', (s * .285, 1.250, -.185), (.170, .155, .125), B4, (0, s * -14, s * 12), 21 + q); fl('Body', (s * .275, 1.010, -.170), (.140, .115, .120), B1, (0, s * -10, 0), 23 + q)
        # Arme: Schulterblock, Oberarm, gewaltiger Unterarm, Faust mit vier Fingern
        A_, E_, FI = f'Arm{s}', f'Elbow{s}', f'Finger{s}'; fl(f'Schulter{s}', (s * .690, 1.475, -.010), (.255, .235, .265), B2, (0, 0, s * -16), 25 + q, 18); fl(f'Schulter{s}', (s * .560, 1.330, .165), (.115, .120, .105), B1, (0, s * 20, 0), 27 + q, 11); fl(A_, (s * .755, 1.215, .060), (.142, .140, .150), B3, (0, 0, s * 20), 29 + q); fl(A_, (s * .690, 1.190, -.090), (.115, .130, .100), B4, (0, 0, s * 18), 31 + q, 11); fl(A_, (s * .640, 1.200, .075), (.085, .120, .115), B2, (0, 0, s * 24), 101 + q, 11); fl(f'Schulter{s}', (s * .470, 1.480, .050), (.105, .110, .150), B4, (0, 0, s * -20), 103 + q, 11); fl(A_, (s * .800, 1.120, .110), (.095, .085, .090), B1, (0, 0, s * 18), 105 + q, 10)
        fl(E_, (s * .800, 1.050, -.050), (.115, .110, .100), B4, (20, 0, s * 12), 33 + q, 11); fl(E_, (s * .880, .905, .160), (.198, .165, .195), B1, (-12, 0, s * 12), 35 + q, 16); fl(E_, (s * .925, .665, .245), (.232, .165, .232), B2, (-8, 0, s * 8), 37 + q, 17); fl(E_, (s * 1.045, .800, .200), (.100, .150, .150), B3, (-10, 0, s * 14), 39 + q, 11); fl(E_, (s * .790, .590, .435), (.082, .118, .078), B3, (-18, 0, s * -14), 41 + q, 10); fl(E_, (s * .800, .470, .470), (.068, .080, .066), B1, (-8, 0, s * 12), 43 + q, 9)
        for i, z in enumerate((.075, .195, .315, .430)): h = (.92, 1.0, 1.04, .94)[i]; fl(FI, (s * 1.015, .475, z), (.090, .105 * h, .056), (B3, B1, B3, B1)[i], (0, 0, s * -8), 45 + q + i, 10); fl(FI, (s * .955, .345, z + .004), (.092 * h, .068, .052), (B1, B2, B1, B2)[i], (0, 0, s * 18), 50 + q + i, 9)
        # Innenseiten von Unterarm, Hüfte und Oberschenkel
        fl(E_, (s * .730, .930, .150), (.080, .120, .130), B2, (-8, 0, s * 14), 107 + q, 11); fl('Body', (s * .410, 1.180, -.040), (.085, .120, .130), B2, (0, 0, s * 8), 109 + q, 11); fl(f'Leg{s}', (s * .165, .600, .050), (.075, .115, .125), B4, (0, 0, s * 8), 111 + q, 10); fl(f'Leg{s}', (s * .300, .570, -.120), (.110, .120, .080), B1, None, 113 + q, 10); fl(f'Knee{s}', (s * .345, .430, -.070), (.110, .080, .085), B4, None, 115 + q, 10)
        # Beine
        L_, K_, F_ = f'Leg{s}', f'Knee{s}', f'Foot{s}'; fl(L_, (s * .268, .630, .030), (.150, .145, .165), B1, (0, 0, s * 12), 55 + q); fl(L_, (s * .385, .615, -.010), (.085, .140, .145), B3, (0, 0, s * 14), 57 + q, 10); fl(K_, (s * .345, .425, .150), (.112, .105, .078), B3, (-10, 0, 0), 59 + q, 11); fl(K_, (s * .355, .290, .000), (.158, .125, .152), B2, (0, 0, s * 4), 61 + q); fl(K_, (s * .345, .330, .130), (.085, .070, .062), B1, (8, 0, 0), 63 + q, 9)
        fl(F_, (s * .368, .130, .020), (.178, .120, .175), B4, (0, s * 6, 0), 65 + q, 13, flach=0.004); [fl(F_, (s * (.368 + dx), .078, .235 + dz), (.062, .078, .105), (B1, B3, B1)[i], (6, s * dx * 90, 0), 67 + q + i, 10, flach=0.004) for i, (dx, dz) in enumerate(((-.118, -.010), (.005, .025), (.125, -.015)))]; fl(F_, (s * .368, .085, -.165), (.105, .085, .090), B2, None, 71 + q, 10, flach=0.004)
        # Kopf
        fl('Head', (s * .128, 1.738, .335), (.138, .052, .078), B3, (14, s * 22, s * 20), 73 + q, 9); fl('Head', (s * .168, 1.590, .270), (.078, .100, .118), B1, (0, s * 18, s * -10), 75 + q, 10); fl('Head', (s * .215, 1.700, .120), (.075, .120, .130), B4, (0, 0, s * -8), 77 + q, 10)
    fl('Head', (0, 1.775, .110), (.205, .135, .215), B2, (-6, 0, 0), 81, 16); fl('Head', (0, 1.825, .285), (.145, .072, .080), B1, (18, 0, 0), 83, 11); fl('Head', (0, 1.655, .372), (.046, .080, .052), B1, (-10, 0, 0), 85, 8); fl('Head', (0, 1.590, -.030), (.170, .130, .100), B4, None, 87, 11)
    fl('Kiefer', (0, 1.462, .285), (.165, .060, .120), B2, (6, 0, 0), 89, 12); [fl('Kiefer', (s * .145, 1.492, .235), (.056, .070, .095), B1, (0, s * 14, s * 8), 91 + s, 9) for s in (1, -1)]
    for i, q in ((1, (.400, 1.930, -.235)), (-1, (-.415, 1.900, -.230)), (0, (.03, 2.045, -.265))): fl(f'Schwebe{i}', q, ((.075, .125, .070), (.082, .110, .072), (.062, .095, .058))[(i + 2) % 3], (B3, B1, B2)[i % 3], (12 * i, 30, 24 * i), 95 + i, 10)
    # Oberflächen
    f.fertig()
    kopf = lambda P: maske(P[:, 1], 1.42, 1.50) * maske(np.abs(P[:, 0]), .36, .28) * maske(P[:, 2], -.10, .02)
    def fuge(P):
        J, E, k = f.naechste(P); u = np.maximum(maske(E, .017, .001) * .85, maske(m.f(P), .013, -.006) * .8); i = np.maximum(maske(E, -.008, -.030), maske(m.f(P), -.010, -.030)); return (u * (1 - i) + i * (.12 + .62 * lava(P) ** 1.3)) * (1 - .86 * kopf(P)), k, J   # tief in der Fuge: Magmamuster, das erst beim Ausholen zu sehen ist
    def fr(P): return riss(P, 4.2, 4, .060, .7, (.25, .65)) * (1 - .95 * kopf(P))
    def fein(P, g_): n = S3.nz(P, 9, 3, 4); z = S3.zellen(P, 30, 5); p_ = np.clip(1 - z[:, 0] * 3.0, 0, 1); b = S3.nz(P * [1, 4.5, 1], 6, 8, 2); r_ = fr(P); return .0095 * n + .0045 * np.abs(b) - .0060 * p_ - .012 * maske(r_, 0, .8), (1 + .16 * n - .30 * p_ + .08 * b)[:, None]
    def fmal(P, C, N, g_):
        u, k, J = fuge(P); n = S3.nz(P, 5, 9, 3); C = C * (.86 + .30 * k[:, 1:2]); C = misch(C, '#8e7c76', .60 * maske(k[:, 0] + .010 * n, .030, .002) * (1 - u)); C = misch(C, '#8a7a76', .30 * maske(N[:, 1] + .3 * n, .55, 1.0)); C = misch(C, '#1c1619', .55 * maske(-N[:, 1] + .2 * n, .3, .9)); return heiss(misch(C, '#6a1c0c', .55 * maske(u, .05, .5)), np.maximum(fr(P), .80 * maske(u, .42, 1.0)))
    fglut = lambda P, C, N, g_: (lambda u: np.clip(glow(np.maximum(fr(P), .92 * maske(u, .30, .95))) + lin('#ff4a10') * (.16 * maske(u, .02, .5))[:, None], 0, 1))(fuge(P)[0])
    for g in FG_: g.fein = fein; g.malen.append(fmal); g.glut = fglut
    def lava(P): z = S3.zellen(P + .05 * np.stack([S3.nz(P, 9, 5 + i, 3) for i in range(3)], 1), 9, 6); e = z[:, 1] - z[:, 0]; return np.clip(np.exp(-(e / .13) ** 1.2) + .16 * S3.nz(P, 12, 4, 3), 0, 1)
    m.fein = lambda P, g_: (-.016 * lava(P) + .003 * S3.nz(P, 22, 3, 3), np.ones((len(P), 1))); maul = lambda P: maske(P[:, 1], 1.47, 1.50) * maske(P[:, 1], 1.585, 1.555) * maske(np.abs(P[:, 0]), .16, .12) * maske(P[:, 2], .20, .27); hitze = lambda P: np.maximum((.05 + .80 * lava(P) ** 1.3) * (1 - .9 * kopf(P)), .85 * maul(P)); m.malen.append(lambda P, C, N, g_: heiss(misch(C, '#241012', .88), hitze(P))); m.glut = lambda P, C, N, g_: glow(hitze(P))
    # Magmakern: Kugel aus Lava in einem Ring aus Eisen und Gold mit Strahlen
    c = V3(0, 1.105, .300); ku = lambda P: np.clip(.50 + .55 * lava(P * 1.6), 0, 1); w.teil(kugelteil(c, (.132, .132, .105), '#ffffff', 20), 'Kern', lambda P, N, C: heiss(misch(C, '#ff7a1c', 1), .45 + .60 * ku(P)), lambda P, N, C: glow(.35 + .70 * ku(P)))
    Qk = basis((0, 0, 1), (0, 1, 0)); w.teil(kristall(.060, .235, 6, 'atlas', '#ffc050', .4, .8).t(0, 1.105, .372), 'Kern', glut='#ffc040', rund=False); eisenreif(w, 'Body', (0, 1.105, .312), (0, 0, 1), .150, .075, .022, n=26, vorn=(0, 1, 0), nieten=12)
    for i in range(8): a = TAU * i / 8; d = V3(sin(a), cos(a), 0); q = c + d * .172 + V3(0, 0, .030); (w.teil if i % 2 == 0 else w.zier)(dorn(q, q + d * (.085 if i % 2 == 0 else .055) + V3(0, 0, .012), .024, AUD, AUH, (0, 0, .08), 6, 3, 'metall', .8), 'Body')
    # Gesicht: Glutaugen, Zähne, Basaltbart, Krone
    for s in (1, -1):
        w.teil(kugel(1, 12 / S.q, 'weiss', '#ffffff').s_(.070, .036, .042).r(0, s * 20, s * 18).t(s * .110, 1.664, .350), 'Head', lambda P, N, C, s=s: misch(misch(C, '#ff8a1c', 1), '#fff4b8', maske(np.linalg.norm((P - [s * .106, 1.660, .386]) * [1, 1.7, .6], axis=1), .050, .020)), lambda P, N, C, s=s: np.clip(lin('#ff8a1c') + lin('#ffe08a') * maske(np.linalg.norm((P - [s * .106, 1.660, .386]) * [1, 1.7, .6], axis=1), .050, .020)[:, None], 0, 1))
        for x, z, l in ((.040, .388, .060), (.092, .368, .084), (.136, .325, .052)): heissdorn(w, 'Kiefer', (s * x, 1.505, z), (s * x * 1.02, 1.505 + l, z + .006), .020, '#3a2a2a', '#ffb054', (0, 0, .06), 5, 3, von=.2)
        for x, z, l in ((.022, .398, .042), (.066, .384, .050), (.114, .350, .044)): heissdorn(w, 'Head', (s * x, 1.565, z), (s * x, 1.565 - l, z + .004), .017, '#3a2a2a', '#ffb054', (0, 0, .06), 5, 3, von=.2)
    for i, x in enumerate((-.110, -.056, 0, .056, .110)): basaltsaeule(w, 'Kiefer', (x, 1.455, .335 - 1.6 * x * x), (x * .6, -1, .16), (.085, .130, .170, .125, .090)[i], .030, 300 + i, B1, .9)
    for i, (x, z, h, rr) in enumerate(((0, .150, .335, .060), (.105, .130, .255, .050), (-.105, .125, .270, .050), (.180, .070, .180, .042), (-.182, .065, .170, .042), (.050, -.010, .235, .046), (-.055, -.015, .220, .046))):
        q = V3(x, 1.880 - .9 * x * x - (.03 if z < 0 else 0), z); e = q + norm(V3(x * 1.9, 1, -.12)) * h; mm = Fo.zacke(q - (e - q) * .15, e, rr, 5, 410 + i, c='#ffffff', stoff='obsidian', ringe=2, flach=.85); k = np.clip(((mm.P - q) @ (e - q)) / ((e - q) @ (e - q)), 0, 1); mm.C = np.clip(mm.C * rampe(('#2e272c', '#4a1c18', '#e04a14', '#ffc060'), k), 0, 1); w.teil(mm, 'Head', glut=spitzenglut(q, e, .35), rund=False)
    # Säulenbasalt auf den Schultern, Splitter am Rücken
    for s in (1, -1):
        for i, (x, z, h, rr) in enumerate(((.655, .000, .345, .074), (.770, .040, .270, .068), (.700, -.130, .295, .070), (.560, -.060, .225, .064), (.610, .125, .190, .062), (.840, -.085, .195, .062), (.745, .165, .150, .056), (.890, .070, .125, .052))): basaltsaeule(w, f'Saeulen{s}', (s * x, 1.625 - 1.2 * max(0, x - .68) ** 1.0 * .8, z), (s * (.10 + 1.15 * (x - .56)), 1, z * .75 - .04), h + .060, rr, 200 + i + (50 if s < 0 else 0), (B1, B3, B2, B1)[i % 4], (.95, .8, .85, .7)[i % 4])
        for x, y, z, dx, dy, l in ((.22, 1.62, -.25, .25, .75, .20), (.33, 1.42, -.27, .45, .55, .17), (.20, 1.30, -.31, .15, .50, .15)): q = V3(s * x, y, z); e = q + norm(V3(s * dx, dy, -.42)) * l; mm = Fo.zacke(q, e, .046, 5, int(1000 * x + y * 10), c='#ffffff', stoff='obsidian', ringe=2, flach=.8); k = np.clip(((mm.P - q) @ (e - q)) / ((e - q) @ (e - q)), 0, 1); mm.C = np.clip(mm.C * rampe(('#2e272c', '#4a1c18', '#e04a14', '#ffb050'), k), 0, 1); w.teil(mm, 'Body', glut=spitzenglut(q, e, .45), rund=False)
        # Eisenschellen mit Dornen an Unterarm und Schienbein
        E, H = w.P[f'Elbow{s}'], V3(s * .930, .620, .370); eisenreif(w, f'Elbow{s}', E * .28 + H * .72, E - H, .232, .075, .024, n=24, dornen=9, dl=.115, vorn=(0, 0, 1)); K, F = w.P[f'Knee{s}'], w.P[f'Foot{s}']; eisenreif(w, f'Knee{s}', (s * .357, .205, -.004), K - F, .168, .058, .018, n=20, nieten=9)
    eisenreif(w, 'Body', (0, .800, .015), (0, 1, 0), .268, .062, .020, .86, 26, nieten=14); glutstein(w, 'Body', (0, .800, .275), (0, 0, 1), (0, 1, 0), .050, .062, .030)
    for i, (x, l) in enumerate(((-.12, .80), (0, 1), (.12, .80))): fo = np.array([(-.058, 0), (.058, 0), (.066, -.17 * l), (0, -.27 * l), (-.066, -.17 * l)]); Q = np.stack([(1, 0, 0), (0, 1, 0), (0, 0, 1)], 1).astype(float); w.teil(klingenplatte(fo, .012, .003, AUD, AU, Q, (x, .775, .262 - x * x * 2), -.27, 0, 'metall'), 'Body'); w.teil(klingenplatte(fo * .86, .026, .006, FE, '#2e2930', Q, (x, .772, .266 - x * x * 2), -.27, 0, 'eisen'), 'Body')
    w.fokus((0, 1.62, .34), .30, 1.5); golem_bewegung(w); return w


def golem_bewegung(w):
    F = beine2(w, .55); ruhe2(w, 7, 2.5); T_ = lambda a: {f'Finger{s}': (0, 0, -s * a) for s in (1, -1)}
    def puls(clip, n, k): w.dehn(clip, 'Kern', lambda p: tuple(1 + k * (glocke((p * n) % 1, .18, .10) + .7 * glocke((p * n) % 1, .46, .10)) for _ in range(3)))
    def schwebe(clip, n, h=.022):
        for i, ph in ((1, 0), (-1, 2.1), (0, 4.0)): w.schieb(clip, f'Schwebe{i}', lambda p, ph=ph: (.010 * sin(p * TAU * n + ph), h * sin(p * TAU * n + ph), .008 * cos(p * TAU * n + ph))); w.dazu(clip, f'Schwebe{i}', lambda p, ph=ph: (9 * sin(p * TAU * n + ph), 16 * sin(p * TAU * n + ph + 1), 7 * cos(p * TAU * n + ph)))
    puls('Idle', 3, .13); schwebe('Idle', 1, .035); w.dazu('Idle', 'Kiefer', lambda p: (3 + 3 * sin(p * TAU * 2) + 9 * glocke(p, .6, .07), 0, 0)); [w.dazu('Idle', f'Finger{s}', lambda p, s=s: (0, 0, s * (8 * sin(p * TAU * 2 + s) + 6))) for s in (1, -1)]
    gehen2(w, F, .82, .150, .125, 11, 24, .030, 9, 13, .60, 24, zeh=.10); puls('Move', 1, .13); schwebe('Move', 1, .040); w.dazu('Move', 'Kiefer', lambda p: (6 + 4 * sin(p * TAU * 2), 0, 0)); [w.dazu('Move', f'Finger{s}', lambda p, s=s: (0, 0, -s * 10)) for s in (1, -1)]
    f = lambda s, *v: {f'Fuss:{F[s]}': v}; K = lambda a: {'Kiefer': (a, 0, 0)}; ke = lambda x: {'Kern.scl': (x, x, x)}; sw = lambda y, z=0: {f'Schwebe{i}.pos': (.10 * i * (1 if y > 0 else -.4), y, z) for i in (1, -1, 0)}
    # Faustschlag: weit ausholen, bei 0,84 s trifft die rechte Faust gerade nach vorn; danach steht sie kurz und der Golem zieht sie schwer zurück
    A = lambda a, y, z, e: {'Arm1': (a, y, z), 'Arm-1': (a, -y, -z), 'Elbow1': (e, 0, 0), 'Elbow-1': (e, 0, 0)}; f0 = {**f(1, 0, 0, 0), **f(-1, 0, 0, 0)}
    Z = {'Root.pos': (0, 0, 0), 'Body': (0, 0, 0), 'Head': (0, 0, 0), **A(0, 0, 0, 0), **K(3), **T_(0), **ke(1), **sw(0)}
    posen(w, 'Attack', 1.42, [(0, {**ke(1)}), (.30, {'Root.pos': (-.02, -.050, -.060), 'Body': (-6, -26, -4), 'Head': (4, 22, 0), 'Arm-1': (24, 0, -26), 'Elbow-1': (-52, 0, 0), 'Arm1': (-40, -10, 10), 'Elbow1': (-30, 0, 0), **K(8), **T_(28), **ke(1.10), **sw(.04)}), (.62, {'Root.pos': (-.04, -.075, -.120), 'Body': (-10, -50, -7), 'Head': (4, 42, 0), 'Arm-1': (46, 0, -40), 'Elbow-1': (-84, 0, 0), 'Arm1': (-66, -16, 14), 'Elbow1': (-40, 0, 0), **K(16), **T_(36), **ke(1.34), **sw(.10, -.05), **f(1, 0, .02, .02)}), (.72, {'Root.pos': (-.04, -.080, -.130), 'Body': (-11, -54, -8), 'Head': (4, 46, 0), 'Arm-1': (50, 0, -42), 'Elbow-1': (-90, 0, 0), **K(20), **ke(1.42), **sw(.12, -.06), **f(1, 0, .10, .10)}),
        (.84, {'Root.pos': (.06, -.115, .240), 'Body': (22, 40, 6), 'Head': (-14, -34, 0), 'Arm-1': (-86, -38, 8), 'Elbow-1': (6, 0, 0), 'Arm1': (34, 0, 30), 'Elbow1': (-34, 0, 0), **K(34), **ke(.88), **sw(-.05, .10), **f(1, 0, 0, .27)}), (.89, {'Root.pos': (.06, -.118, .245), 'Body': (24, 44, 7), 'Head': (-15, -37, 0), 'Arm-1': (-85, -42, 8), 'Elbow-1': (9, 0, 0), **K(30), **ke(.92), **sw(-.07, .11)}), (.98, {'Root.pos': (.05, -.112, .225), 'Body': (22, 40, 6), 'Head': (-13, -34, 0), 'Arm-1': (-80, -38, 6), 'Elbow-1': (-2, 0, 0), 'Arm1': (26, 0, 26), 'Elbow1': (-32, 0, 0), **K(22), **ke(1.06), **sw(-.02, .06), **f(1, 0, 0, .25)}), (1.18, {'Root.pos': (.01, -.070, .070), 'Body': (8, 8, 2), 'Head': (-6, -8, 0), 'Arm-1': (-30, -10, -10), 'Elbow-1': (-44, 0, 0), 'Arm1': (2, 0, 12), 'Elbow1': (-18, 0, 0), **K(10), **T_(12), **ke(1.10), **sw(.04), **f(1, 0, .07, .10)}), (1.42, {**Z, **f0})])
    # Hammerschlag: beide Fäuste über den Kopf, bei 0,84 s krachen sie vor ihm in den Boden
    posen(w, 'Attack2', 1.42, [(0, {**ke(1)}), (.18, {'Root.pos': (0, -.095, -.02), 'Body': (20, 0, 0), 'Head': (-10, 0, 0), **A(14, 0, 16, -34), **K(4), **T_(20), **ke(1.08), **sw(-.03)}), (.56, {'Root.pos': (0, .004, -.090), 'Body': (-22, 0, 0), 'Head': (6, 0, 0), **A(-150, 0, 4, -30), **K(30), **T_(40), **ke(1.36), **sw(.14, -.05)}), (.70, {'Root.pos': (0, .010, -.100), 'Body': (-26, 0, 0), 'Head': (10, 0, 0), **A(-162, 0, -8, -40), **K(36), **ke(1.44), **sw(.17, -.06), **f(1, 0, .10, .06)}),
        (.84, {'Root.pos': (0, -.170, .165), 'Body': (47, 0, 0), 'Head': (-34, 0, 0), **A(-66, -30, 0, 4), **K(38), **ke(.86), **sw(-.08, .08), **f(1, .04, 0, .22), **f(-1, -.02, 0, -.04)}), (.89, {'Root.pos': (0, -.176, .170), 'Body': (48, 0, 0), 'Head': (-36, 0, 0), **A(-67, -32, 0, 5), **K(32), **ke(.92), **sw(-.11, .09)}), (1.00, {'Root.pos': (0, -.170, .155), 'Body': (45, 0, 0), 'Head': (-28, 0, 0), **A(-63, -28, 0, 2), **K(22), **ke(1.06), **sw(-.04, .05)}), (1.20, {'Root.pos': (0, -.090, .050), 'Body': (20, 0, 0), 'Head': (-10, 0, 0), **A(-22, -10, 8, -26), **K(10), **T_(16), **ke(1.10), **sw(.04), **f(1, .02, .06, .09), **f(-1, -.01, 0, -.02)}), (1.42, {**Z, **f0})])
    posen(w, 'Hit', .42, [(0, {**ke(1)}), (.09, {'Root.pos': (0, -.045, -.090), 'Body': (-14, 13, 5), 'Head': (-14, -16, 8), 'Arm1': (-22, 0, 24), 'Arm-1': (-18, 0, -20), **K(28), **ke(1.30), **sw(.10, -.08)}), (.42, Z)])
    posen(w, 'Death', 1.6, [(0, {**ke(1)}), (.16, {'Root.pos': (0, 0, -.12), 'Body': (-20, 10, 6), 'Head': (-26, -10, 8), **A(-40, 0, 44, -30), **K(40), **ke(1.5), **sw(.16, -.05)}), (.52, {'Root.pos': (0, -.13, -.08), 'Body': (22, -10, -6), 'Head': (24, 0, -10), **A(-14, 0, 12, -24), **K(14), **ke(1.1), **sw(-.10)}), (.70, {'Root.pos': (0, -.15, -.10), 'Body': (4, 8, 5), 'Head': (-16, 0, 6), **A(-30, 0, 30, -20), **K(34), **ke(1.35)}), (1.06, {'Root': (-80, 0, 0), 'Root.pos': (0, .26, -.18), 'Body': (-4, 0, 0), 'Head': (-14, 0, 6), **A(-44, 0, 50, -14), **K(22), **ke(1.0), **sw(-.42, .10)}), (1.18, {'Root': (-73, 0, 0), 'Root.pos': (0, .30, -.18), 'Head': (10, 0, 4), **A(-22, 0, 58, -14)}), (1.32, {'Root': (-85, 0, 0), 'Root.pos': (0, .27, -.18), 'Body': (-2, 0, 0), 'Head': (-6, 14, 10), **A(-6, 0, 62, -10), **K(10), **ke(.82)}), (1.6, {'Root': (-86, 0, 0), 'Root.pos': (0, .27, -.18), 'Head': (-4, 20, 12), **A(-2, 0, 64, -8), **K(6), **ke(.72)})], frei=[(0, 0), (.62, 0), (1.0, 1), (1.6, 1)])
    # Schulterblock und Basaltsäulen folgen dem Arm nur zu einem Teil, damit die Säulen beim Ausholen oben bleiben
    for c in w.clips.values():
        for s in (1, -1):
            q = c['rot'].get(f'Arm{s}')
            if q is not None: q = q * np.where(q[:, 3:] < 0, -1, 1) * .36 + np.array([0, 0, 0, .64]); c['rot'][f'Schulter{s}'] = q / np.linalg.norm(q, axis=1, keepdims=True)
