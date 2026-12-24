"""Verschneite Bäume des Frostwalds. Maße, Ursprung und Namen wie bei den bisherigen Bäumen."""
from frost import *


@modell('TanneGross', 'Alte Frosttanne', 'Bäume', 'RF_TanneGross', stufen=1, ao=0.9, note='Zweiglagen mit Schneepolstern wiegen sich im Wind')
def tanne_g(a): fichte(a, 1.75, 11.2, 3.0, NADELN['gross'], 0.34, 1201, 24, 11, 0.44, 0.40)


@modell('TanneMittel', 'Frosttanne', 'Bäume', 'RF_TanneMittel', stufen=1, ao=0.8, note='Zweiglagen mit Schneepolstern wiegen sich im Wind')
def tanne_m(a): fichte(a, 1.12, 7.08, 2.26, NADELN['mittel'], 0.22, 1211, 19, 10, 0.42, 0.40)


@modell('TanneKlein', 'Junge Frosttanne', 'Bäume', 'RF_TanneKlein', stufen=1, ao=0.5, note='Zweiglagen mit Schneepolstern wiegen sich im Wind')
def tanne_k(a): fichte(a, 0.40, 3.24, 1.15, NADELN['klein'], 0.10, 1221, 14, 8, 0.36, 0.42, schnee=0.7)


FROSTLAUB = {'birke': ['#1c5a6c', '#4a9cae', '#94d4dc', '#f0fcff'], 'ranke': ['#1e5478', '#4694b8', '#8cd2e2', '#e8fbff'], 'busch': ['#18606a', '#369286', '#78ceb2', '#dcf8ee']}


@modell('TanneKahl', 'Kahler Winterbaum', 'Bäume', 'RF_TanneKahl', stufen=1, ao=0.8, note='Feines Astwerk mit Schnee auf jedem Ast')
def kahl(a): kahlbaum(a, [(0, -0.3, 0), (0.07, 1.1, 0.03), (-0.05, 2.5, -0.04), (0.08, 4.0, 0.03), (0.02, 5.0, 0), (0.05, 5.85, 0)], [0.30, 0.23, 0.19, 0.14, 0.085, 0.02], '#a88c84', 1231, 12, 4, 0.42, 0.26, wurzel=1.2, auf=0.75)


@modell('Frostbirke', 'Frostbirke', 'Bäume', 'RF_Frostbirke', stufen=1, ao=0.8, note='Reifblätter unter Schneehauben, jede Wolke wiegt sich')
def birke(a):
    B = np.array([[-1.35, 5.95, -0.2, 0.72, 0.42, 0.68], [0.35, 5.70, 0.3, 0.95, 0.52, 0.9], [-1.15, 4.65, 0.5, 0.80, 0.42, 0.72], [1.55, 4.75, -0.1, 0.78, 0.44, 0.74], [0.85, 4.15, 0.95, 0.66, 0.38, 0.62], [-0.05, 3.55, -1.15, 0.68, 0.38, 0.64], [-1.75, 3.35, 0.15, 0.70, 0.38, 0.64], [1.60, 2.90, 0.5, 0.66, 0.36, 0.62], [-0.2, 5.0, -0.9, 0.7, 0.42, 0.66]])
    P, R = [(0, -0.25, 0), (0.08, 1.2, 0.02), (-0.04, 2.6, -0.03), (0.06, 4.0, 0.03), (0.05, 5.3, 0), (0.12, 6.35, 0.05)], [0.24, 0.19, 0.16, 0.12, 0.08, 0.025]
    a += stamm(P, R, 18, 'birke', '#f4f6fc', 0.8, 0.35, 5, seed=1241); a += aeste(a, P, R, B, '#eef0f8', 'birke', rf=0.44, seed=1242, zweige=3, heb=0.10); frostlaub(a, B, 5200, 0.20, 0.13, FROSTLAUB['birke'], 'spitz', 1243, grad=1.5, haengen=0.35)
    if nah(): a += rundhaube(0.62, 0.14, 1244, 0.03, 0.06, 22, 4, spitz=0.10)


@modell('Rankenbaum', 'Lichterbaum', 'Bäume', 'RF_Rankenbaum', stufen=1, ao=0.9, note='Hängende Ranken mit Leuchtkristallen schwingen sacht')
def ranke(a):
    B = np.array([[-1.55, 6.55, 0.1, 0.85, 0.46, 0.80], [0.1, 6.45, 0.5, 0.95, 0.52, 0.9], [1.25, 6.15, -0.3, 0.88, 0.48, 0.82], [-1.95, 5.35, -0.5, 0.80, 0.44, 0.76], [2.35, 5.15, 0.4, 0.86, 0.46, 0.80], [-2.40, 4.05, 0.6, 0.80, 0.42, 0.74], [0.0, 4.35, 1.75, 0.78, 0.42, 0.72], [2.45, 3.75, -0.6, 0.82, 0.44, 0.76], [0.2, 4.9, -1.75, 0.84, 0.46, 0.78], [0.0, 5.6, -0.3, 1.1, 0.6, 1.0]])
    P, R = [(0, -0.3, 0), (-0.12, 1.0, 0.04), (0.10, 2.2, -0.05), (-0.06, 3.6, 0.05), (0.08, 5.0, 0), (0.05, 6.3, 0)], [0.46, 0.35, 0.30, 0.24, 0.15, 0.05]
    a += stamm(P, R, 20, 'rinde', '#a08480', 1.3, 0.7, 6, rille=0.09, seed=1251, dreh_=0.3); a += aeste(a, P, R, B, '#a08480', rf=0.52, seed=1252, zweige=3, heb=0.12); frostlaub(a, B, 5600, 0.22, 0.12, FROSTLAUB['ranke'], 'lanze', 1253, grad=1.2, haengen=0.4)
    g = np.random.default_rng(1254); N = je(voll=22, pc=16, q=9, pcm=9, pcf=6, qm=6, qf=4)
    for i in range(N):
        b = B[i % len(B)]; w = g.uniform(0, TAU); r = g.uniform(0.35, 0.85); p = np.array([b[0] + np.cos(w) * b[3] * r, b[1] - b[4] * 0.55, b[2] + np.sin(w) * b[5] * r]); l = g.uniform(0.9, 1.9); K = M()
        if nah():
            K = rohr(np.stack([0.03 * np.sin(np.linspace(0, 6, 7) + i), -np.linspace(0, l, 7), 0.03 * np.cos(np.linspace(0, 5, 7) + i)], 1) if S.art != 'q' else [(0, 0, 0), (0, -l, 0)], 0.011, je(voll=6, pc=4, q=3) / max(S.q, 1e-6), 'halm', '#3f8a94', zu=False)
            if S.art != 'q': z = je(voll=9, pc=4); t = (np.arange(z) + 0.5) / z; w2 = t * 19 + i; K = K + blaetter(np.stack([0 * t, -l * t, 0 * t], 1), np.stack([np.cos(w2), -0.7 + 0 * t, np.sin(w2)], 1), np.stack([0 * t, 1 + 0 * t, 0 * t], 1) + 0.01, 0.10, 0.055, rampe(FROSTLAUB['ranke'], 0.55 + 0.3 * t), 'lanze', je(voll=2, pc=1), 'blatt', 'laub')
        F = CYAN if i % 3 else '#d8b8ff'; mat = 'aqua' if i % 3 else 'lila'
        for j, y in enumerate(((0.62, 1.0) if nah() and S.art != 'q' else (1.0,))): K = K + kristall(0.055 * (1.25 if j or S.art in ('q', 'pcm', 'pcf', 'qm', 'qf') else 0.8), 0.24 * (1 if j or not nah() else 0.7), je(voll=6, pc=5, q=4, pcm=3, pcf=3, qm=3, qf=3), mat, F).t(0, -l * y - 0.10, 0)
        a.teil(K.t(*p), tuple(p), pendelt(g.uniform(3, 6), 2 + i % 3, (np.cos(w), 0, np.sin(w)), ph=g.uniform(0, 1)))
    if nah(): a += rundhaube(1.0, 0.16, 1255, 0.04, 0.06, 26, 4, spitz=0.14)


@modell('Busch', 'Schneebusch', 'Pflanzen', 'RF_Busch', stufen=2, ao=0.35, note='Dichtes Reiflaub, Schnee auf jeder Kuppe')
def busch(a):
    B = np.array([[-0.62, 0.50, 0.12, 0.50, 0.36, 0.48], [0.55, 0.52, 0.20, 0.52, 0.38, 0.48], [0.0, 0.62, -0.42, 0.55, 0.42, 0.46], [-0.30, 0.92, 0.0, 0.50, 0.38, 0.46], [0.38, 1.02, -0.05, 0.46, 0.36, 0.44], [0.0, 0.46, 0.55, 0.50, 0.34, 0.42], [0.95, 0.36, -0.15, 0.36, 0.28, 0.36], [-0.98, 0.34, -0.10, 0.34, 0.26, 0.34]]); g = np.random.default_rng(1261)
    if nah():
        for b in B: a += stamm([(0.05 * np.sign(b[0]), -0.05, 0), (b[0] * 0.45, b[1] * 0.45, b[2] * 0.45), tuple(b[:3])], [0.045, 0.032, 0.012], 7, 'rinde', '#6a5048', rille=0, seg=3, zu=False)
    frostlaub(a, B, 3600, 0.135, 0.085, FROSTLAUB['busch'], 'spitz', 1262, grad=1.0, haengen=0.15, dicke=0.075, bis=58)


@modell('Frostbeeren', 'Frostbeerenstrauch', 'Pflanzen', 'RF_Frostbeeren', stufen=2, ao=0.25, note='Rote Beeren mit Schneemützen', misch=.5)
def beeren(a):
    g = np.random.default_rng(1271); Z = [(-0.36, 0.98, 0.10), (0.05, 1.12, -0.06), (0.40, 0.90, 0.05), (-0.46, 0.60, 0.22), (0.46, 0.55, -0.18), (0.10, 0.78, 0.38), (-0.14, 0.72, -0.40), (0.38, 0.38, 0.36), (-0.32, 0.34, -0.32)]; rc = '#6e4a44'
    for i, z in enumerate(Z):
        z = np.array(z); P = [(0.03 * np.sign(z[0]), -0.04, 0.02 * np.sign(z[2])), z * [0.45, 0.42, 0.45] + g.normal(0, 0.02, 3), z * [0.85, 0.8, 0.85] + g.normal(0, 0.02, 3), z]
        a += stamm(P, [0.030, 0.022, 0.014, 0.006] if not fern() else [0.035] * 4, 7, 'rinde', rc, rille=0, seg=3, zu=False)
        n = je(voll=16, pc=7, q=4, pcf=2, qf=1); t = g.uniform(0.35, 0.98, n); A = np.array([bei(P, q) for q in t]); w = g.uniform(0, TAU, n); L = np.stack([np.cos(w), g.uniform(-0.1, 0.6, n), np.sin(w)], 1); gr = je(voll=1, pc=1.35, q=1.7, pcf=2.4, qf=3.0); m = blaetter(A, L, np.stack([0 * w, 1 + 0 * w, 0 * w], 1), 0.13 * gr, 0.075 * gr, rampe(FROSTLAUB['busch'], g.uniform(0.2, 0.75, n)), 'spitz')
        b = je(voll=11, pc=7, q=4, pcf=2, qf=1); D = fib(b, i); rb = 0.036 * je(voll=1, pc=1.15, q=1.5, pcf=2.0, qf=2.7)
        for k, d in enumerate(D):
            c = z + d * 0.062 * [1, 0.85, 1]; m = m + kugel(rb, je(voll=12, pc=6, q=4, pcf=4, qf=4) / max(S.q, 1e-6), 'pilz', ['#d8203c', '#f03c50', '#b4142e'][k % 3], 0.55).t(*c).stoff('atlas')
            if S.art == 'voll': m = m + dreh([(0, rb * 1.02), (rb * 0.3, rb * 0.96)], 6, 'pilz', '#3a1420').t(*c).stoff('atlas')
        m = m + rundhaube(0.082, 0.045, 1280 + i, 0.004, 0.025, 14, 3).t(z[0], z[1] + 0.052, z[2]); a.wiege(m, tuple(P[2]), 1.8, 2 + i % 3, (z[2], 0, -z[0]), ph=i * 0.13)
    if nah(): a += rundhaube(0.34, 0.07, 1290, 0.02, 0.03, 20, 3)


EISBLUETE = ['#2233c4', '#2f6cf0', '#4fa8ff', '#8ad6ff', '#dcf8ff']


def bluetenkranz(p, r, n, auf, breite, F, seed, ph=0.0, fein=2, haeng=0.30, falz=0.16, form='oval', ax=(0.05, 1, 0.08), t0=0.0):
    """Ein Kranz Blütenblätter an p. Der Verlauf F läuft im Blatt vom Kelch bis zur Spitze (auf: 0 = flach, 1 = geschlossen)."""
    g = np.random.default_rng(seed); p = np.asarray(p, float); ax = norm(np.asarray(ax, float)); x = norm(np.cross(ax, [0.3, 0.2, 1.0])); y = np.cross(ax, x); w = (np.arange(n) + ph) * TAU / n + g.uniform(-0.06, 0.06, n); d = x * np.cos(w)[:, None] + y * np.sin(w)[:, None]
    rr = r * g.uniform(0.92, 1.06, n); L = norm(d * (1 - auf) + ax * (0.12 + auf)); O = norm(ax * (1 - auf * 0.6) - d * auf * 0.7); m = blaetter(p + d * r * 0.05, L, O, rr, rr * breite, np.ones((n, 3)), form, fein, 'bluete', 'gras', 0.40, g, falz, haeng, quer=1.0, verl=(1, 1))
    t = np.linalg.norm(m.P - p, axis=1) / r; m.C = np.clip(rampe(F, t0 + (1 - t0) * np.clip(t, 0, 1) ** 1.15) * 1.18, 0, 1); return m


@modell('Eisblume', 'Eisblume', 'Pflanzen', 'RF_Eisblume', stufen=2, ao=0.12, note='Drei Kränze eisblauer Blütenblätter, Kelch leuchtet, Knospe am Seitentrieb')
def eisblume(a):
    g = np.random.default_rng(1301); top = np.array([0.02, 0.70, 0.0]); m = stiel([(0, -0.02, 0), (0.015, 0.35, 0.01), tuple(top)], 0.016, 0.009, ('#1c5a60', '#5ab4b4'), 7, 5)
    n = je(voll=9, pc=7, q=5, pcf=4, qf=3); w = np.arange(n) * GOLDW; h = g.uniform(0.42, 0.78, n); m = m + halme(np.stack([np.cos(w) * 0.02, 0 * w, np.sin(w) * 0.02], 1), np.stack([np.cos(w), 0 * w, np.sin(w)], 1), h, 0.060 * je(voll=1, pc=1.1, q=1.3, pcf=1.6, qf=2.0), ['#114a52', '#2f8a8a', '#7cd0cc', '#eaffff'], g.uniform(0.15, 0.45, n), seed=1302, form=lambda t: np.clip(1.02 - t, 0, 1) ** 0.5 * (0.5 + 0.9 * np.sin(np.pi * np.clip(t, 0, 1) ** 0.8)), dreh_=0.25)
    f = je(voll=3, pc=3, q=1, pcf=0, qf=0); m = m + bluetenkranz(top, 0.225, je(voll=8, pc=8, q=7, pcf=5, qf=5), 0.20, 0.56, EISBLUETE, 1303, 0, f, 0.40, 0.14)
    if nah(): m = m + bluetenkranz(top + [0, 0.012, 0], 0.180, je(voll=7, pc=7, q=5), 0.46, 0.58, EISBLUETE, 1304, 0.5, je(voll=3, pc=3, q=1), 0.26, 0.18)
    if S.art in ('voll', 'pc'):
        m = m + bluetenkranz(top + [0, 0.022, 0], 0.125, 6, 0.70, 0.62, ['#4a28c0', '#7a58f4', '#b4a0ff', '#eee8ff'], 1305, 0.2, je(voll=3, pc=1), 0.18, 0.20)
        kn = np.array([-0.150, 0.52, 0.075]); m = m + stiel([(0.012, 0.27, 0.008), (-0.075, 0.40, 0.040), tuple(kn)], 0.009, 0.006, ('#2a7a7a', '#5ab4b4'), 5, 3) + bluetenkranz(kn, 0.105, 5, 0.80, 0.70, EISBLUETE, 1306, 0, je(voll=3, pc=1), 0.10, 0.24, ax=(-0.5, 1, 0.25)) + bluetenkranz(kn - [0, 0.006, 0], 0.050, 4, 0.55, 0.60, ['#1c5a60', '#5ab4b4', '#a8e4dc'], 1307, 0.4, 0, ax=(-0.5, 1, 0.25))
    if nah(): m = m + kugel(0.040, je(voll=10, pc=8, q=6), 'halm', '#3a3fb0', 1).s_(1, 0.62, 1).t(top[0], top[1] + 0.016, top[2]).stoff('gras')   # Blütenboden: schließt die Mitte der Kränze
    a.wiege(m, (0, 0, 0), 2.6, 3); K = kristall(0.030, 0.105, je(voll=6, pc=5, q=4, pcf=3, qf=3), 'aqua', '#d8ffff').t(top[0], top[1] + 0.07, top[2]); K = K + (sum((kugel(0.009, je(voll=6, pc=4), 'metall', GOLD, 1).t(top[0] + np.cos(v) * 0.045, top[1] + 0.085 + 0.014 * (i % 2), top[2] + np.sin(v) * 0.045) for i, v in enumerate(np.linspace(0, TAU, je(voll=10, pc=7))[:-1])), M()) if S.art in ('voll', 'pc') else M()); a.teil(K, (0, 0, 0), pendelt(2.6, 3))


@modell('Frostfarn', 'Frostfarn', 'Pflanzen', 'RF_Frostfarn', stufen=2, ao=0.25, note='Überhängende, fein gefiederte Wedel mit Reifspitzen, junge Wedel noch eingerollt')
def farn(a):
    g = np.random.default_rng(1311); n = je(voll=11, pc=9, q=7, pcf=5, qf=4); FA = ['#0f4c58', '#25888a', '#6cccc4', '#f0ffff']
    for i in range(n):
        w = i * GOLDW; l = g.uniform(0.85, 1.25) * (1 - 0.15 * (i % 3)); d = np.array([np.cos(w), 0, np.sin(w)]); hoch = g.uniform(0.75, 1.0); t = np.linspace(0, 1, 13); A = np.stack([d[0] * 0.70 * l * t ** 1.4, hoch * l * 1.86 * (t - 0.40 * t ** 2.6), d[2] * 0.70 * l * t ** 1.4], 1); m = stiel([tuple(p) for p in A[::4]], 0.010, 0.003, ('#15505a', '#6ac4bc'), 5, 4) if not fern() else M()
        k = je(voll=26, pc=17, q=9, pcf=4, qf=2); u = np.linspace(0.14, 0.985, k); P = np.array([bei(A, q) for q in u]); T = norm(np.gradient(P, axis=0)) if k > 1 else np.tile(d, (k, 1)); s = norm(np.cross([0, 1.0, 0], d)); br = 0.27 * l * np.sin(np.clip(0.20 + 0.80 * u, 0, 1) * np.pi) ** 0.75
        for sg in (-1, 1): L = norm(s * sg * 0.9 + T * (0.40 + 0.45 * u[:, None]) + [0, -0.10, 0]); O = norm(np.cross(T, np.tile(s, (k, 1)))); O = O * np.sign(O[:, 1:2] + 1e-9); m = m + blaetter(P, L, O, br, br * (0.20 + 1.5 / k), rampe(FA, 0.30 + 0.62 * u ** 1.4 + g.normal(0, 0.04, k)), 'lanze', je(voll=2, pc=1, q=0), 'blatt', 'gras', 0.5, g, verl=(0.70, 1.7))
        a.wiege(m, (0, 0, 0), 2.2, 2 + i % 3, (d[2], 0, -d[0]), ph=i * 0.17)
    if S.art in ('voll', 'pc'):   # junge Wedel, oben zur Schnecke eingerollt
        for i in range(3):
            w = 0.9 + i * 2.2; d = np.array([np.cos(w), 0, np.sin(w)]); h = 0.34 + 0.09 * i; q = np.linspace(0, 1, je(voll=16, pc=9)); r = 0.055 * (1 - 0.72 * q); v = q * 3.4 * np.pi / 2; C = d * 0.075 + [0, h, 0]
            B = [tuple(d * 0.03), tuple(d * 0.05 + [0, h * 0.55, 0])] + [tuple(C + d * (-0.0 + 0) + d * (-np.cos(b) * c + 0.0) * 1.0 + np.array([0, np.sin(b) * c, 0]) + d * 0.02) for b, c in zip(v, r)]
            a.wiege(rohr(spline(B, 1), lambda t: 0.013 - 0.007 * t, je(voll=7, pc=5) / max(S.q, 1e-6), 'halm', '#58b8ac').stoff('gras'), (0, 0, 0), 1.6, 3, ph=0.3 * i)
    if nah(): a += rundhaube(0.20, 0.06, 1319, 0.02, 0.03, 16, 3)


@modell('Schneegras', 'Schneegras', 'Pflanzen', 'RF_Schneegras', stufen=2, ao=0.10, note='Bereifte Halme in einem Schneepolster')
def schneegras(a):
    g = np.random.default_rng(1321); n = je(voll=54, pc=17, q=8, pcf=5, qf=3); w = np.arange(n) * GOLDW; r = 0.07 * np.sqrt((np.arange(n) + 0.5) / n); h = 0.57 * g.uniform(0.55, 1.05, n); a.wiege(halme(np.stack([np.cos(w) * r, 0 * w - 0.02, np.sin(w) * r], 1), np.stack([np.cos(w), 0 * w, np.sin(w)], 1), h, 0.017 * je(voll=1, pc=1.6, q=2.4, pcf=3.4, qf=5.0), ['#1a5258', '#3f9490', '#a0dcd4', '#ffffff'], g.uniform(0.15, 0.6, n), seed=1322, dreh_=0.3, licht=0.06), (0, 0, 0), 3.0, 3)
    if nah(): a += rundhaube(0.125, 0.045, 1323, 0.01, 0.02, 14, 3)


@modell('Leuchtpilze', 'Leuchtpilze', 'Pflanzen', 'RF_Leuchtpilze', stufen=2, ao=0.15, note='Hüte glimmen, Lamellen und Reifperlen')
def pilze(a):
    g = np.random.default_rng(1331)
    for i, (x, z, h, r, mat, c, c2) in enumerate(((0.20, 0.02, 0.60, 0.165, 'aqua', '#5fe0f0', '#d8ffff'), (-0.05, 0.18, 0.50, 0.185, 'lila', '#b48cf4', '#f0e0ff'), (-0.24, -0.02, 0.44, 0.145, 'aqua', '#5fe0f0', '#d8ffff'), (0.06, -0.22, 0.36, 0.115, 'lila', '#b48cf4', '#f0e0ff'), (-0.20, 0.27, 0.20, 0.07, 'aqua', '#5fe0f0', '#d8ffff'))):
        if fern() and i > 2: continue
        n = je(voll=30, pc=13, q=8, pcf=6, qf=5) / max(S.q, 1e-6); y = h - r * 0.75; nx, nz = x * 0.18, z * 0.18; a += rohr(spline([(x, -0.02, z), (x + nx * 0.4, y * 0.5, z + nz * 0.4), (x + nx, y + 0.02, z + nz)], je(voll=5, pc=2, q=1)), lambda t: r * (0.30 - 0.12 * t + 0.10 * np.exp(-t * 9)), n * 0.6, 'pilz', '#e8dcc4', zu=False)
        pf = [(r * 0.16, -0.02), (r * 0.80, -r * 0.20), (r * 1.0, -r * 0.16), (r * 1.02, -r * 0.02), (r * 0.90, r * 0.30), (r * 0.62, r * 0.60), (r * 0.28, r * 0.74), (0, r * 0.77)]; H = dreh(spline(pf, je(voll=4, pc=2, q=1), (1, 2)), n, 'pilz', None, hart=60); q = np.clip((H.P[:, 1] / r + 0.2) / 0.95, 0, 1); H.C = misch(c, c2, 1 - q * 0.9)[:, :3] * (0.72 + 0.35 * q)[:, None]; K = H.stoff(mat)
        if S.art == 'voll': K = K + sum((quader(r * 0.58, 0.010, 0.0035, 'lamelle', 0, 0, c2, bs=1).t(r * 0.52, -r * 0.20, 0).r(0, v, 0) for v in np.arange(0, 360, 15)), M()).stoff(mat)
        if nah():
            z_ = je(voll=9, pc=5, q=3); D = fib(z_ * 2, i)[:z_]
            for d in D: K = K + kugel(r * 0.075, je(voll=8, pc=5, q=4) / max(S.q, 1e-6), 'pilz', '#ffffff').t(d[0] * r * 0.80, r * (0.18 + 0.58 * d[1]), d[2] * r * 0.80).stoff(mat)
        a.teil(K.r(np.degrees(nz), 0, -np.degrees(nx)).t(x + nx, y + r * 0.1, z + nz), (x, 0, z), pulst(0.035, 2 + i % 3, ph=i * 0.2))
    if nah(): a += rundhaube(0.33, 0.05, 1339, 0.02, 0.03, 20, 3)


@modell('Stumpf', 'Baumstumpf mit Schnee', 'Pflanzen', 'RF_Stumpf', stufen=2, ao=0.35, note='Jahresringe, Wurzeln, halb verschneit')
def stumpf(a):
    n = 22; a += stamm([(0, -0.15, 0), (0.0, 0.15, 0), (0.02, 0.5, 0), (0.0, 0.98, 0.0)], [0.62, 0.56, 0.50, 0.52], n, 'rinde', '#7a5a4c', 0.75, 0.22, 7, rille=0.07, seed=1341, zu=False); nr = je(voll=9, pc=4, q=2, pcf=1, qf=1); g = np.random.default_rng(1342); k = je(voll=40, pc=18, q=9, pcf=7, qf=6); th = np.linspace(0, TAU, k + 1); P = []; RS = je(voll=0.525, pc=0.54, q=0.555, pcf=0.56, qf=0.56)   # Schnittfläche reicht bis in die Rinde
    for j in range(nr + 1): q = j / nr; P.append(np.stack([np.cos(th) * RS * q, 0 * th + 0.975 + 0.016 * np.sin(q * 26) * (S.art == 'voll') * (1 - q ** 6) + 0.010 * q ** 6, np.sin(th) * RS * q], 1))
    P = np.array(P).transpose(1, 0, 2); T = nach_oben(_netz_holz(P, k + 1, nr + 1)); rr = np.linalg.norm(T.P[:, [0, 2]], axis=1) / 0.5; T.C = misch('#f0c898', '#b8845c', 0.5 + 0.5 * np.sin(rr * 38 + 0.8 * np.sin(np.arctan2(T.P[:, 2], T.P[:, 0]) * 3))) * (1 - 0.3 * rr ** 4)[:, None] if nah() else np.tile(lin('#dcb088'), (len(T.P), 1)); a += T
    a += rundhaube(0.36, 0.13, 1343, 0.03, 0.05, 22, 5, oval=0.8).t(-0.13, 0.97, 0.10)
    if nah():
        for w in (0.5, 2.2, 3.9, 5.2): a += rundhaube(0.13, 0.05, int(w * 100), 0.01, 0.03, 12, 3).t(np.cos(w) * 0.70, 0.16, np.sin(w) * 0.70)
        for w, y, r in ((1.2, 0.55, 0.13), (1.5, 0.70, 0.10), (0.95, 0.38, 0.09)): a += dreh(spline([(0, 0.0), (r * 0.7, -0.012), (r, 0.0), (r * 0.8, 0.03), (0, 0.045)], 3), 16, 'pilz', '#e8c890', hart=180).t(np.cos(w) * 0.52, y, np.sin(w) * 0.52)


def _netz_holz(P, nu, nv): F = bau._gitter(nu, nv); Q = P.reshape(-1, 3); f = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]); F = F[np.linalg.norm(f, axis=1) > 1e-12]; return M(Q, normalen(Q, F), uv('eiche', Q[:, 0], Q[:, 2] + 0.7, 0.2, 0.7), None, None, F)


@modell('Baumstamm', 'Umgestürzter Stamm', 'Pflanzen', 'RF_Baumstamm', stufen=2, ao=0.35, note='Mit Schneerücken, Aststumpf und Pilzen')
def baumstamm(a):
    g = np.random.default_rng(1351); P = [(-2.48, 0.42, 0), (-1.2, 0.40, 0.04), (0.2, 0.41, -0.03), (1.4, 0.40, 0.02), (2.48, 0.42, 0)]; R = [0.42, 0.40, 0.385, 0.37, 0.36]; m = stamm(P, R, 20, 'rinde', '#8a6a5c', 0, rille=0.05, seed=1352, zu=False); m.C = np.clip(m.C * 1.3, 0, 1); a += m
    for sx, r in ((-1, 0.42), (1, 0.36)):
        nr, k = je(voll=8, pc=3, q=1, pcf=1, qf=1), je(voll=36, pc=16, q=8, pcf=6, qf=6); th = np.linspace(0, TAU, k + 1); Q = np.array([np.stack([np.full(k + 1, sx * (2.48 + 0.015 * np.sin(j * 2.2) * (S.art == 'voll'))), 0.42 + np.sin(th) * r * j / nr, np.cos(th) * r * j / nr], 1) for j in range(nr + 1)]).transpose(1, 0, 2); T = _netz_holz(Q, k + 1, nr + 1); T.U = uv('eiche', T.P[:, 1], T.P[:, 2] + 0.7, 0.2, 0.7)
        if T.N[:, 0].sum() * sx < 0: T.F = T.F[:, ::-1]; T.N = -T.N
        rr = np.hypot(T.P[:, 1] - 0.42, T.P[:, 2]) / r; T.C = misch('#f0c898', '#b8845c', 0.5 + 0.5 * np.sin(rr * 30)) * (1 - 0.35 * rr ** 4)[:, None] if nah() else np.tile(lin('#dcb088'), (len(T.P), 1)); a += T
    a += stamm([(0.75, 0.62, -0.05), (0.88, 1.10, -0.12), (1.02, 1.55, -0.10)], [0.15, 0.11, 0.075], 10, 'rinde', '#8a6858', rille=0.05, zu=True, seed=1353, dunkel=1.0); a += rundhaube(0.085, 0.05, 1354, 0.01, 0.03, 12, 3).t(1.02, 1.55, -0.10)
    a += schneelauf([(-2.38, 0.79, 0), (-1.2, 0.76, 0.04), (0.2, 0.755, -0.03), (0.62, 0.74, 0)], 0.27, 0.15, 1355, 5, 0.18); a += schneelauf([(1.12, 0.73, 0.02), (1.7, 0.74, 0.02), (2.40, 0.75, 0)], 0.24, 0.13, 1356, 5, 0.18)
    if nah():
        for x, y, r in ((-1.5, 0.46, 0.12), (-1.32, 0.58, 0.09), (1.75, 0.50, 0.10)): a += dreh(spline([(0, 0.0), (r * 0.7, -0.012), (r, 0.0), (r * 0.8, 0.03), (0, 0.045)], 3), 16, 'pilz', '#e8c890', hart=180).t(x, y, 0.37)
        a += zapfenreihe((-2.2, 0.62, 0.30), (0.4, 0.60, 0.28), 13, (0.05, 0.2), 0.018, 1357)


@modell('Eisschilf', 'Eisschilf', 'Pflanzen', 'RF_Eisschilf', stufen=2, ao=0.15, note='Rohrkolben mit Schneemützen')
def schilf(a):
    g = np.random.default_rng(1361); n = je(voll=26, pc=13, q=8, pcf=5, qf=4); w = np.arange(n) * GOLDW; r = 0.12 * np.sqrt((np.arange(n) + 0.5) / n); a.wiege(halme(np.stack([np.cos(w) * r, 0 * w - 0.03, np.sin(w) * r], 1), np.stack([np.cos(w), 0 * w, np.sin(w)], 1), g.uniform(0.7, 1.25, n), 0.040 * je(voll=1, pc=1.2, q=1.5, pcf=2.0, qf=2.4), ['#174e58', '#3a8a90', '#94d0cc', '#f8ffff'], g.uniform(0.1, 0.45, n), seed=1362, dreh_=0.4), (0, 0, 0), 2.2, 3)
    z = je(voll=8, pc=7, q=5, pcf=4, qf=2)
    for i in range(z):
        v = i * GOLDW + 0.5; h = g.uniform(1.12, 1.52); d = np.array([np.cos(v), 0, np.sin(v)]) * g.uniform(0.20, 0.42); t = np.linspace(0, 1, 4); A = np.stack([d[0] * t ** 1.6, h * t, d[2] * t ** 1.6], 1); m = stiel([tuple(p) for p in A], 0.010, 0.007, ('#3a7a74', '#b8d8b0'), 5, 3); e = A[-1]
        T = norm(A[-1] - A[-2]); q = lambda s_: tuple(e + T * s_); ko = rohr([q(-0.24), q(-0.225), q(-0.13), q(-0.03), q(-0.015)], lambda t: 0.030 * np.clip(np.sin(np.pi * np.clip(t * 0.9 + 0.05, 0, 1)) ** 0.35, 0.3, 1), je(voll=12, pc=7, q=5, pcf=4, qf=3) / max(S.q, 1e-6), 'fell', '#a8683a', zu=nah()).stoff('gras'); ko = ko + (rundhaube(0.034, 0.045, i, 0.004, 0.03, 10, 3).t(*q(-0.02)).stoff('gras') if nah() else M()); a.wiege(m + ko, (0, 0, 0), 2.6, 2 + i % 3, (d[2], 0, -d[0]), ph=i * 0.19)
    if nah(): a += rundhaube(0.24, 0.05, 1369, 0.02, 0.03, 16, 3)
