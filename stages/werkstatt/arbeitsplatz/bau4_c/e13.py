D='/tmp/claude-0/s/770833075347/scratchpad/bau4_c/neu/'
p=D+'m_natur.py'; s=open(p).read()
# --- Sandfall
i=s.index("@modell('Sandfall'"); j=s.index("def staub(r, seed=1")
sf='''@modell('Sandfall', 'Sandfall', G, 'SG_Sandfall', stufen=2, ao=0.6, note='Sand rinnt aus einem Felsspalt: durchscheinende Schleier aus feinen Strähnen drehen sich, Körner fallen, Staub stiebt auf')
def sandfall(a):
    ph = rng(130).uniform(0, 6, 5)
    def fn(u, v): w = u * TAU; e = 1 + 0.05 * np.sin(3 * w + ph[0]) + 0.03 * np.sin(6 * w + ph[1]); h = 1.05 * np.clip(1 - v, 0, 1) ** 1.25 - 0.30 * np.exp(-(v / 0.12) ** 2); ru = (0.05 * np.sin(11 * w + ph[2]) + 0.025 * np.sin(27 * w)) * np.sin(np.pi * v) * (S.art in ('voll', 'pc')); return np.stack([np.cos(w) * v * 2.2 * e, h + ru - 0.03 * v ** 4, np.sin(w) * v * 2.18 * e], -1)
    a += sandflaeche(fn, je(voll=120, pc=22, q=12, pcf=8, qf=6), je(voll=30, pc=7, q=4, pcf=3, qf=2), 131); g = rng(132)
    # Felsspalt, aus dem der Sand rinnt: Brocken im Kranz, innen eine Sandzunge
    for i in range(je(voll=6, pc=6, q=5, pcf=3, qf=0)): w = i * TAU / je(voll=6, pc=6, q=5, pcf=3, qf=3) + 0.35 * np.sin(i * 2.7); s_ = 0.50 + 0.16 * np.sin(i * 4.1 + 1); a += wackerstein(s_, 620 + i, flach=0.95 + 0.15 * np.sin(i * 1.9), lagen=4).r(180 if i % 2 else 0, 40 * i, 0).t(np.cos(w) * (0.36 + s_ * 0.72), 11.98 + 0.16 * np.sin(i * 3.3) + (0.5 if i % 2 else 0), np.sin(w) * (0.36 + s_ * 0.72))
    if nah(): a += sandflaeche(lambda u, v: np.stack([np.cos(u * TAU) * (0.34 + 0.34 * v + 0.05 * np.sin(3 * u * TAU)), 11.90 + 0.42 * v ** 0.6 + 0.05 * np.sin(5 * u * TAU), np.sin(u * TAU) * (0.34 + 0.34 * v + 0.05 * np.sin(3 * u * TAU))], -1), je(voll=40, pc=12, q=7), je(voll=8, pc=2, q=1), 133)
    farbe = lambda t, v, P: rampe(['#f2cf94', '#e6b878', '#f6dcae'], 0.5 + 0.32 * np.sin(v * 9.0) + 0.18 * np.sin(v * 31.0 + 4 * t)) * (0.84 + 0.20 * t)[..., None]
    def vorhang(w0, breit, r0, r1, dreh, seed, ho=12.05):
        """Ein Schleier: v = Lage quer dazu, t = 0 an der Kante, 1 über dem Sandkegel; wird im Fallen breiter und lockerer."""
        p = rng(seed).uniform(0, TAU, 4)
        def fl(t, v):
            w = w0 + dreh * t + breit * (0.62 + 0.75 * t ** 1.6) * (v - 0.5) * 2 + 0.05 * np.sin(5 * t + p[0]); R = r0 + (r1 - r0) * (0.30 * t ** 0.5 + 0.25 * t + 0.45 * t ** 5) + (0.035 + 0.05 * t) * np.sin(7 * v + p[1] + 3 * t) + 0.05 * t * np.sin(17 * v + p[2]); y = ho + 0.10 * np.sin(6 * v + p[3]) * (1 - t) - (ho - 1.02 + 0.62 * np.clip(R - 0.30, 0, 2)) * t
            return np.stack([np.cos(w) * R, y, np.sin(w) * R], -1)
        return fl
    def gruppe(L, faeden, breite, tuch=True):
        m = M()
        for k, (w0, breit, r0, r1, dr, seed) in enumerate(L):
            fl = vorhang(w0, breit, r0, r1, dr, seed); q = breit / 0.6
            if tuch: m = m + schleiertuch(fl, seed, je(voll=44, pc=12, q=6, pcf=4, qf=2), je(voll=5, pc=2, q=2, pcf=1, qf=1), farbe, (0.16, 0.84), (0, 1), 0.32, (0.03, 0.16))
            if tuch and nah(): m = m + schleiertuch(vorhang(w0 + 0.05, breit * 0.62, r0 * 0.92, r1 * 0.90, dr, seed + 7), seed + 1, je(voll=40, pc=9, q=5), je(voll=4, pc=2, q=1), farbe, (0.10, 0.90), (0, 0.80), 0.45, (0.02, 0.45))
            m = m + straehnen(fl, max(2, int(round(faeden * q))) if faeden else 0, seed + 2, je(voll=16, pc=6, q=4, pcf=0, qf=0), lambda t: breite * (0.45 + 0.9 * t), farbe, (-0.10, 1.10), 0.45, 0.40, 0.8)
        return m
    a.teil(gruppe([(0.2, 0.62, 0.30, 0.86, 1.15, 210), (1.9, 0.40, 0.27, 0.72, 1.35, 220), (3.3, 0.70, 0.31, 0.94, 1.05, 230), (5.05, 0.34, 0.28, 0.78, 1.25, 240)][:je(voll=4, pc=4, q=4, pcf=3, qf=3)], je(voll=44, pc=9, q=4, pcf=0, qf=0), je(voll=0.016, pc=0.034, q=0.050)), (0, 0, 0), dreht(2))
    if nah(): a.teil(gruppe([(1.0, 0.55, 0.16, 0.46, -0.9, 250), (4.1, 0.75, 0.18, 0.52, -0.7, 260)], je(voll=34, pc=6, q=2), je(voll=0.014, pc=0.030, q=0.045)), (0, 0, 0), dreht(-1))
    for i in range(8 if nah() else 0):   # fallende Fetzen und Körner
        x, z = np.sin(i * 1.7) * 0.30, np.cos(i * 2.3) * 0.30; y = 12.0 - 0.19 * i; m = koerner(je(voll=26, pc=6, q=2), (0.26, 0.9, 0.26), je(voll=0.022, pc=0.030, q=0.038), SANDH, 140 + i); pp = g.uniform(0, TAU, 2)
        def fetzen(t, v, pp=pp): w = v * TAU; return np.stack([0.20 * np.cos(w) + 0.03 * np.sin(7 * t + pp[0]), 1.15 - 2.3 * t + 0.5 * np.sin(w * 2 + pp[1]), 0.20 * np.sin(w) + 0.03 * np.cos(6 * t)], -1)
        m = m + straehnen(fetzen, je(voll=9, pc=3, q=1), 270 + i, je(voll=8, pc=4, q=2), lambda t: je(voll=0.022, pc=0.035, q=0.05) + 0 * t, farbe, (0, 1), 0.5, 0.5); a.teil(m.t(x, y - 0.6, z), (x, y, z), Motion('tropfen', bob=5.28, bob_c=6, smin=0.45, ph=i / 8))
    # aufstiebender Kranz um die Fallstelle: nach außen gebogene Schwaden, davor aufquellender Staub
    hell = lambda t, v, P: rampe(['#d8ac70', '#f0cf98', '#fff2d6'], 0.25 + 0.75 * t)
    def kranz(seed, r0, r1, h, n=5, wind=0.5):
        p = rng(seed).uniform(0, TAU, 3)
        def fl(t, v): w = v * TAU + wind * t; f = 0.72 + 0.28 * np.sin(n * v * TAU + p[0]) + 0.12 * np.sin(2 * n * v * TAU + p[1]); R = r0 + (r1 - r0) * t ** 0.85 * (0.8 + 0.25 * f); return np.stack([np.cos(w) * R, 1.05 * np.clip(1 - R / 2.2, 0, 1) ** 1.25 - 0.10 + h * f * np.sin(np.pi * np.clip(t, 0, 1.05) * 0.62) ** 0.9, np.sin(w) * R], -1)
        return fl
    if nah():
        K = M()
        for j, (r0, r1, h, wd) in enumerate(((0.62, 1.55, 0.80, 0.55), (0.50, 1.10, 1.15, 0.75))[:je(voll=2, pc=2, q=1)]):
            fl = kranz(280 + j, r0, r1, h, 5 + 2 * j, wd); nl = je(voll=9, pc=6, q=5)
            for q in range(nl): K = K + schleiertuch(lambda t, v, fl=fl: fl(t, v), 290 + 10 * j + q, je(voll=14, pc=4, q=3), je(voll=6, pc=2, q=2), hell, ((q + 0.02) / nl, (q + 1.28) / nl), (0, 1), 0.30, (0.02, 0.65))
            K = K + straehnen(fl, je(voll=90, pc=16, q=5), 310 + j, je(voll=9, pc=3, q=2), lambda t: je(voll=0.020, pc=0.038, q=0.055) * (0.6 + 0.8 * t), hell, (0, 1), 0.35, 0.45)
        a.teil(K, (0, 0.5, 0), Motion('starr', spin=1, smin=0.93, smax=1.07, s_c=4)); 
    for i in range(je(voll=6, pc=5, q=3, pcf=0, qf=0)): w = i * TAU / je(voll=6, pc=5, q=3, pcf=3, qf=3) + 0.4; r = 0.85 + 0.15 * np.sin(i * 2.2); p = (r * np.cos(w), 0.72, r * np.sin(w)); a.teil(staub(0.40, 150 + i).t(*p), p, Motion('dampf', bob=0.55, bob_c=4, smax=1.9, ph=i * 0.618 % 1))
    if fern(): a += schleiertuch(kranz(280, 0.5, 1.6, 0.9, 3, 0.3), 291, 3, 5, hell, (0, 1), (0, 1), 0.0, (0.01, 0.4)) if S.art == 'pcf' else M()
'''
s=s[:i]+sf+s[j:]
# --- Staub
i=s.index("def staub(r, seed=1"); j=s.index("@modell('Treibsand'")
s=s[:i]+'''def staub(r, seed=1, farben=('#d0a468', '#eccb94', '#fff2da')):
    """Aufgewirbelter Staub: durchscheinende, ineinander gerollte Schwaden, am Rand in Strähnen zerfasert, mit fliegenden Körnern."""
    g = rng(seed); out = M(); f = lambda t, v, P: rampe(list(farben), 0.15 + 0.85 * np.clip(v, 0, 1))
    for j in range(je(voll=5, pc=3, q=2, pcf=1, qf=1)):
        p = g.uniform(0, TAU, 3); w0 = j * 2.399963 + p[0] * 0.1; sp = 1.15 + 0.35 * g.uniform(); Rj = r * (0.36 + 0.16 * j ** 0.7)
        def fl(t, v, p=p, w0=w0, sp=sp, Rj=Rj): gl = np.sin(np.pi * np.clip(t, 0, 1)) ** 0.7; w = w0 + sp * 1.8 * (t - 0.5) + 0.45 * v; R = Rj * (1 + 0.55 * v ** 2 * gl + 0.25 * t); return np.stack([np.cos(w) * R, r * (-0.10 + gl * (0.55 + 0.16 * np.sin(5 * t + p[2])) * (1.30 * v - 0.42 * v ** 3)), np.sin(w) * R], -1)
        out = out + schleiertuch(fl, seed + 11 * j, je(voll=18, pc=5, q=4, pcf=3, qf=2), je(voll=6, pc=2, q=1), f, (0.0, 0.95), (0, 1), 0.30, (0.3, 0.3)) + straehnen(fl, je(voll=9, pc=2, q=0), seed + 11 * j + 1, je(voll=8, pc=4, q=0), lambda t: 0.055 * r * (1 + 0 * t), f, (0.55, 1.20), 0.5, 0.5)
    z = je(voll=34, pc=8, q=3, pcf=0, qf=0)
    if z: w = g.uniform(0, TAU, z); q = r * g.uniform(0.5, 1.35, z); out = out + viele(kristall(1.0, 3.0, 4, 'atlas', '#ffffff'), np.stack([np.cos(w) * q, r * g.uniform(-0.05, 0.80, z), np.sin(w) * q], 1), achsen(np.stack([-np.sin(w), 0.6 + 0 * w, np.cos(w)], 1)), r * g.uniform(0.016, 0.040, z), rampe(['#c08a50', '#ffe6b8'], g.uniform(0, 1, z)))
    return out


'''+s[j:]
# --- Sandwirbel
i=s.index("@modell('Sandwirbel'"); j=s.index("a += wehenkreis(0.12, 1.1, 0.16, 183)",i); e=s.index("\n",s.index("a.teil(staub(0.24, 185 + i)",j))
s=s[:i]+'''@modell('Sandwirbel', 'Sandteufel', G, 'SG_Sandwirbel', stufen=2, ao=0.3, note='Trichter aus durchscheinenden, ausgefransten Sandschleiern, innen gegenläufig, Kiesel und Körner kreisen, Staub steigt auf')
def sandwirbel(a):
    H = 3.45; mitte = lambda s: np.stack([0.11 * np.sin(s * 4.0), 0 * s, 0.08 * np.sin(s * 5.2)], -1); rad = lambda s, r0, r1: r0 + (r1 - r0) * np.clip(s, 0, 2) ** 1.45 + 0.12 * np.exp(-np.clip(s, 0, 2) / 0.05)
    def bahn_(w0, wind, gang, r0, r1, lippe, seed, s0=0.0, s1=1.0):
        """Ein schräg aufsteigendes Band: t läuft nach oben, v quer dazu; die Oberkante rollt nach außen."""
        p = rng(seed).uniform(0, TAU, 4)
        def fl(t, v): s = np.clip(s0 + (s1 - s0) * t + gang / H * (v - 0.45) * (0.55 + 0.75 * t) + 0.012 * np.sin(11 * t + p[2]), 0.004, 1.07); w = w0 + wind * (s0 + (s1 - s0) * t) + 0.20 * v; R = rad(s, r0, r1) * (1 + 0.06 * np.sin(5 * t + p[3]) + 0.035 * np.sin(7 * v + p[0] + 4 * t)) + lippe * (0.20 + s) * np.clip(v, 0, 2) ** 2.2 - 0.30 * lippe * np.clip(1 - v, 0, 2) ** 2; return mitte(s) + np.stack([np.cos(w) * R, H * s, np.sin(w) * R], -1)
        return fl
    def farbe(unten, oben): return lambda t, v, P: rampe([unten, '#e4b878', oben, '#fff6e2'], np.clip(P[..., 1] / H, 0, 1) * 0.80 + 0.16 * v + 0.05 * np.sin(v * 23 + 7 * t))
    def wirbel(n, seed, r0, r1, wind, breit, lippe, faeden, br, fb):
        g = rng(seed); m = M(); gang = H * TAU / wind / n * breit
        for i in range(n):
            s0 = 0.34 * (i % 3) / 2 * (i > 0) * nah(); s1 = 1.0 - 0.16 * ((i * 2) % 3) / 2; fl = bahn_(i * TAU / n + g.uniform(-0.2, 0.2), wind, gang * g.uniform(0.85, 1.2), r0, r1, lippe, seed + 3 * i, s0, s1); k = s1 - s0
            m = m + schleiertuch(fl, seed + 5 * i, max(3, int(je(voll=84, pc=20, q=11, pcf=7, qf=5) * k)), je(voll=7, pc=3, q=2, pcf=1, qf=1), fb, (0.02, 0.98), (0, 1), 0.34, (0.10, 0.42))
            m = m + straehnen(fl, int(faeden * 0.55), seed + 5 * i + 1, je(voll=22, pc=8, q=5, pcf=0, qf=0), lambda t: br * (0.45 + 1.0 * t), fb, (0.72, 1.32), 0.65, 0.45, 0.7) + straehnen(fl, int(faeden * 0.45), seed + 5 * i + 2, je(voll=22, pc=8, q=5, pcf=0, qf=0), lambda t: br * (0.35 + 0.8 * t), fb, (-0.30, 0.55), 0.55, 0.55, 0.7)
        return m
    a.teil(wirbel(je(voll=6, pc=5, q=4, pcf=3, qf=3), 180, 0.10, 0.98, 6.6, 1.15, 0.12, je(voll=34, pc=9, q=3, pcf=0, qf=0), je(voll=0.011, pc=0.020, q=0.032), farbe('#b07c44', '#f4d8a4')), (0, 0, 0), Motion('starr', spin=6, bob=0.05, bob_c=2)); g = rng(181)
    if nah():
        a.teil(wirbel(je(voll=4, pc=3, q=2), 182, 0.05, 0.62, 8.6, 1.20, 0.07, je(voll=22, pc=6, q=2), je(voll=0.010, pc=0.018, q=0.028), farbe('#8c5a2c', '#e8c48a')), (0, 0, 0), Motion('starr', spin=10, bob=0.04, bob_c=3))
        for j, (z, k, r_) in enumerate(((je(voll=52, pc=16, q=6), 4, (0.016, 0.042)), (je(voll=190, pc=40, q=10), 7, (0.008, 0.017)))):   # Kiesel und feine Körner auf Kreisbahnen
            w = g.uniform(0, TAU, z); s = g.uniform(0.02, 1.0, z); R = rad(s, 0.10, 0.98) * g.uniform(0.75, 1.15, z) + g.uniform(0.04, 0.26, z); a.teil(viele(kristall(1.0, (1.5, 3.4)[j], je(voll=(6, 4)[j], pc=(4, 3)[j], q=3), 'atlas', '#ffffff'), mitte(s) + np.stack([np.cos(w) * R, 0.06 + H * s, np.sin(w) * R], 1), achsen(g.normal(0, 1, (z, 3)) if j == 0 else np.stack([-np.sin(w), 0.25 + 0 * w, np.cos(w)], 1)), g.uniform(*r_, z), rampe([('#8a5230', '#d8a468'), ('#d8a868', '#fff0cc')][j], g.uniform(0, 1, z))), (0, 0, 0), Motion('starr', spin=k, bob=0.12, bob_c=2 + j, ph=0.4 * j))
    a += wehenkreis(0.12, 1.1, 0.16, 183) if nah() else M()
    for i in range(je(voll=6, pc=5, q=3, pcf=0, qf=0)): w = i * 2.4; p = (0.46 * np.cos(w), 0.12, 0.46 * np.sin(w)); a.teil(staub(0.30, 185 + i).t(*p), p, Motion('dampf', bob=0.42, bob_c=3, smax=1.5, ph=i * 0.618 % 1))'''+s[e:]
open(p,'w').write(s)
