D='/tmp/claude-0/s/770833075347/scratchpad/bau4_c/neu/'
def ers(s,a,b,n=1): assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
p=D+'m_natur.py'; s=open(p).read()
s=ers(s,"ecken=je(voll=8, pc=7, q=6, pcf=5, qf=4))","ecken=je(voll=8, pc=7, q=6, pcf=6, qf=6))")
s=ers(s,"            if tuch and nah(): m = m + schleiertuch(","            if tuch and S.art in ('voll', 'pc'): m = m + schleiertuch(")
s=ers(s,"koerner(je(voll=26, pc=6, q=2), (0.26, 0.9, 0.26)","koerner(je(voll=26, pc=5, q=1), (0.26, 0.9, 0.26)")
s=ers(s,"straehnen(fetzen, je(voll=9, pc=3, q=1), 270 + i","straehnen(fetzen, je(voll=9, pc=2, q=1), 270 + i")
s=ers(s,"for j in range(je(voll=5, pc=3, q=2, pcf=1, qf=1)):\n        p = g.uniform(0, TAU, 3); w0","for j in range(je(voll=5, pc=2, q=2, pcf=1, qf=1)):\n        p = g.uniform(0, TAU, 3); w0")
s=ers(s,"180, 0.10, 0.96, 6.6, 1.15, 0.10,","180, 0.10, 0.93, 6.6, 1.15, 0.08,")
open(p,'w').write(s)
p=D+'m_lager.py'; s=open(p).read()
i=s.index("def kiste(w, h, d, seed=1"); j=s.index("# ------------------------------------------------------------------ Brunnen, Karren, Stand")
s=s[:i]+'''ZEDER = ['#fff4e4', '#ffe6c8', '#f2d2ac', '#fffaf0', '#f8dcb8']; ZEDERD = '#e2b88c'; SCHLIFF = '#dca068'
def abgewetzt(m, c=SCHLIFF, hell=0.10):
    """Runde Kanten achsparalleler Hölzer hell scheuern: Fasendreiecke bekommen blanke, trockene Holzfarbe statt der Lasur."""
    if not len(m.F): return m
    y0, hh, *_ = STREIFEN['eiche']; q = np.abs(m.N[m.F].mean(1)); q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); k = (q.max(1) < 0.93) & (m.K == 0)
    if not k.any(): return m
    a = m.kopie(); a.F = m.F[~k]; a.K = m.K[~k]; b = m.kopie(); b.F = m.F[k]; b.K = m.K[k]; u, i = np.unique(b.F, return_inverse=True); P = m.P[u]; o = np.argsort(-np.ptp(P, 0))
    b = M(P, m.N[u], uv('knochen', P[:, 0] + P[:, 1] + P[:, 2], 0.6 * (P[:, 0] - P[:, 2]) + 0.2 * P[:, 1], None), lin(c) * (0.88 + hell + 0.16 * rauschen(P, 9, 5, 2)[:, None]), None, i.reshape(-1, 3), b.K); return a + b
def eckkeil(l, h, t, seed=1):
    """Sand in einer Kehle: liegt auf y = 0 und an z = 0 an, läuft nach +z und zu den Enden aus. Länge in x."""
    p = rng(seed).uniform(0, 6, 2); hoehe = lambda x: (0.55 + 0.30 * np.sin(5 * x + p[0]) + 0.15 * np.sin(11 * x + p[1])) * np.clip(1 - np.abs(x) ** 3, 0, 1)
    return sandflaeche(lambda u, v: np.stack([(u - 0.5) * l, h * hoehe(2 * u - 1) * (1 - v) ** 1.5 + 0.002, t * v * (0.4 + 0.6 * hoehe(2 * u - 1))], -1), je(voll=18, pc=5, q=3), je(voll=5, pc=2, q=1), seed, '#f6dcae')
def eckhaufen(r, h, seed=1):
    """Vom Wind in eine Ecke gelegter Sand (Ecke im Ursprung, offen nach +x und +z)."""
    p = rng(seed).uniform(0, 6, 2); return sandflaeche(lambda u, v: np.stack([np.sin(u * np.pi / 2) * r * v * (0.85 + 0.2 * np.sin(5 * u + p[0])), h * (1 - v) ** 1.4 + 0.002, np.cos(u * np.pi / 2) * r * v * (0.85 + 0.2 * np.sin(5 * u + p[0]))], -1), je(voll=12, pc=4, q=2), je(voll=6, pc=2, q=1), seed, '#f6dcae')
def kiste(w, h, d, seed=1, c=0, offen=False):
    """Bretterkiste aus trockenem Zedernholz: einzelne Bretter mit Maserung und blanken Kanten, Rahmen, Streben, Lapisbänder, Messingecken, Sand in den Ecken; Boden im Ursprung."""
    g = rng(seed); m = M(); st, gl = lack(LAPIS); x0, z0 = w / 2, d / 2; voll_ = S.art == 'voll'; ton_ = lambda: ZEDER[(c + int(g.integers(len(ZEDER)))) % len(ZEDER)]; o = 0.8
    if fern():
        m = block(w - 0.02, h, d - 0.02, seed, '#f4d8b4', 0.0, 0, 'eiche', ohne='-y', bahn=0.30, lf=True).t(0, h / 2, 0)
        return m + sum((block(0.055, h + 0.012, d + 0.006, 3, LAPIS, 0, 0, st, ohne='-y', g=gl, bahn=0.4).t(s * w * 0.36, h / 2 + 0.006, 0) for s in (-1, 1)), M()) if S.art == 'pcf' else m
    n = je(voll=5, pc=4, q=0); H_ = M()
    if voll_ or S.art == 'pc':
        bh = h / n; H_ = H_ + (quader(w - 0.06, h - 0.03, d - 0.06, 'eiche', 0, 0, ZEDERD).f('#6a5040').t(0, h / 2 - 0.006, 0) if not offen else M())
        for s in (-1, 1):   # Bretter ringsum: jedes mit eigenem Ton und eigener Maserung, leicht verzogen
            for i in range(n):
                y = (i + 0.5) * bh; dv = g.uniform(-0.004, 0.004, 2); b_ = bh - 0.009 - g.uniform(0, 0.006); f_ = je(voll=0.007, pc=0.0)
                if voll_: H_ = H_ + quader(w - 0.04, b_, 0.022, 'eiche', f_, 0, ton_(), tl=0.12, skal=o, lf=True).t(0, y + dv[0], s * (z0 - 0.020)) + quader(0.022, b_, d - 0.05, 'eiche', f_, 2, ton_(), tl=0.12, skal=o, lf=True).t(s * (x0 - 0.020), y + dv[1], 0)
                else: H_ = H_ + block(w - 0.04, b_, 0.022, seed + i, ton_(), 0, 0, 'eiche', ohne='-x +x ' + ('-z' if s > 0 and not offen else '+z' if s < 0 and not offen else '-y'), bahn=0.12).t(0, y + dv[0], s * (z0 - 0.020)) + block(0.022, b_, d - 0.05, seed + 9 + i, ton_(), 0, 0, 'eiche', ohne='-z +z ' + ('-x' if s > 0 and not offen else '+x' if s < 0 and not offen else '-y'), bahn=0.12).t(s * (x0 - 0.020), y + dv[1], 0)
        if not offen:
            for i in range(n): z = (i + 0.5) / n * d - z0; H_ = H_ + (quader(w - 0.01, 0.024, d / n - 0.010, 'eiche', 0.007, 0, ton_(), tl=0.12, skal=o, lf=True) if voll_ else block(w - 0.01, 0.024, d / n - 0.010, seed + 20 + i, ton_(), 0, 0, 'eiche', ohne='-y', bahn=0.12)).t(0, h - 0.012 + g.uniform(-0.002, 0.002), z)
    else: H_ = H_ + block(w - 0.03, h - 0.004, d - 0.03, seed, ton_(), 0.0, 0, 'eiche', ohne='-y', bahn=0.16, lf=True).t(0, h / 2 - 0.002, 0)
    def leiste(l, b, t, ax, f=0.008): q = (l, b, t) if ax == 0 else (b, l, t) if ax == 1 else (t, b, l); return quader(*q, 'eiche', f, ax, ZEDERD if ax == 1 else ton_(), tl=0.14, skal=o, lf=True) if voll_ else kantholz_(q, f if S.art == 'pc' else 0, ZEDERD if ax == 1 else ZEDER[2], seed + ax)
    for s in (-1, 1):   # Rahmen
        H_ = H_ + sum((leiste(h - 0.006, 0.075, 0.030, 1).t(x * (x0 - 0.037), h / 2, s * (z0 - 0.004)) for x in (-1, 1)), M()) + sum((leiste(w - 0.15, 0.062, 0.026, 0).t(0, y, s * (z0 - 0.006)) for y in (0.036, h - 0.036)), M())
        if nah() and S.art != 'q': H_ = H_ + sum((leiste(d - 0.05, 0.062, 0.024, 2).t(s * (x0 - 0.006), y, 0) for y in (0.036, h - 0.036)), M())
    m = m + abgewetzt(H_)
    if S.art != 'q':
        for s in (-1, 1): m = m + sum((abgewetzt(balken((-x0 + 0.08, 0.07 if q else h - 0.07, 0), (x0 - 0.08, h - 0.07 if q else 0.07, 0), 0.052, 0.013 + 0.004 * q, ZEDER[3 * q], (0, 0, s), je(voll=0.006, pc=0.0), skal=o)).t(0, 0, s * (z0 - 0.009)) for q in (0, 1)), M())
    for x in (-0.36, 0.36): m = m + (block(0.050, h + 0.018, d + 0.044, 3, LAPIS, je(voll=0.004, pc=0.004, q=0), 0, st, ohne='-y', g=gl, bahn=0.3).t(x * w, h / 2 + 0.009, 0) if not offen else sum((block(0.050, h + 0.012, 0.014, 3, LAPIS, je(voll=0.004, pc=0, q=0), 0, st, g=gl, bahn=0.3).t(x * w, h / 2 + 0.002, s * (z0 + 0.015)) for s in (-1, 1)), M()))
    if S.art != 'q': m = m + nagel([(x * w, y, s * (z0 + 0.024)) for x in (-0.36, 0.36) for y in (0.05, h * 0.5, h - 0.04) for s in ((-1, 1) if voll_ else (1,))], 0.011)
    for sx in (-1, 1):   # Messingecken, um die Kante gebogen
        for sz in (-1, 1): m = m + sum((quader(0.10, 0.10, 0.012, 'metall', je(voll=0.003, pc=0, q=0), 0, GOLD, g=1.0).t(sx * (x0 - 0.046), y, sz * (z0 + 0.014)) for y in (0.055, h - 0.045)), M()) + (sum((quader(0.012, 0.10, 0.10, 'metall', je(voll=0.003, pc=0, q=0), 1, GOLD, g=1.0).t(sx * (x0 + 0.002), y, sz * (z0 - 0.030)) for y in (0.055, h - 0.045)), M()) if S.art != 'q' else M())
    # Sand: auf den unteren Leisten, in den Kehlen des Rahmens, auf dem Deckel in den Ecken
    for s in (-1, 1): m = m + eckkeil(w - 0.17, 0.060, 0.024, seed + 30 + s).r(0, 0 if s > 0 else 180, 0).t(0, 0.067, s * (z0 - 0.009))
    if not offen and S.art != 'q': m = m + sum((eckhaufen(r_, h_, seed + 40 + k).r(0, w_, 0).t(px * (x0 - 0.02), h + 0.004, pz * (z0 - 0.02)) for k, (px, pz, w_, r_, h_) in enumerate(((-1, -1, 0, 0.26, 0.030), (1, -1, -90, 0.20, 0.024), (-1, 1, 90, 0.17, 0.020)))), M())
    return rein(m)
def kantholz_(q, f, c, seed=1): return block(*q, seed, c, f, 0, 'eiche', bahn=0.12, lf=True) if f else block(*q, seed, c, 0, 0, 'eiche', bahn=0.12)


@modell('Kisten', 'Handelskisten', G, 'SG_Kisten', stufen=2, ao=0.3, note='Kisten aus trockenem Zedernholz mit blanken Kanten, Lapisbändern und Messingecken, Sand in den Ecken; offene Kiste mit Papyrusrollen; Tuch weht')
def kisten(a):
    a += kiste(0.94, 0.66, 0.94, 71, 0).r(0, 3, 0).t(-0.98, 0, 0.0) + kiste(0.90, 0.64, 0.92, 72, 1, offen=nah()).r(0, -4, 0).t(1.00, 0, 0.02); a += kiste(0.92, 0.65, 0.92, 73, 2).t(0.0, 0, -0.03); a += kiste(0.90, 0.63, 0.88, 74, 3).r(0, -3, 0).t(-0.42, 0.665, -0.02)
    if nah():
        a += sandflaeche(lambda u, v: np.stack([(u - 0.5) * 0.80, 0.13 + 0.05 * np.sin(5 * u + 1) * np.sin(4 * v) + 0.07 * np.abs(2 * u - 1) ** 3 + 0.05 * np.abs(2 * v - 1) ** 3, (v - 0.5) * 0.82], -1), je(voll=20, pc=5, q=2), je(voll=20, pc=5, q=2), 70, '#f0d2a0').r(0, -4, 0).t(1.0, 0, 0.02); g = rng(75)
        for i in range(je(voll=15, pc=7, q=4)): p = A(1.0 + g.uniform(-0.26, 0.26), 0.24 + 0.09 * (i % 4), 0.02 + g.uniform(-0.24, 0.24)); w = g.uniform(0, 180); l = g.uniform(0.40, 0.60); q = rohr([(-l / 2, 0, 0), (l / 2, 0, 0)], je(voll=0.045, pc=0.045, q=0.055), seg(14, 6, 5), 'papier', '#f6e2b0') + (sum((dreh([(0.046, -0.02), (0.052, 0), (0.046, 0.02)], seg(14, 6), 'samt', [KARNEOL, LAPIS, TUER][i % 3], laengs=False).r(0, 0, 90).t(x, 0, 0) for x in (-0.03, 0.03)), M()) if S.art != 'q' else M()); a += q.r(0, w, g.uniform(-22, 32)).t(*p)
        a += krug(0.42, 0, TUERKIS).r(-14, 0, 12).t(1.25, 0.30, -0.18); a += sack(0.42, 76).t(0.42, 0.66, -0.12)
        if S.art != 'q': a += seil([(-1.30, 0.67, 0.46), (-1.32, 0.40, 0.55), (-1.22, 0.10, 0.56), (-1.05, 0.012, 0.58), (-0.85, 0.015, 0.60)], 0.014)
        a += sum((eckkeil(l, 0.10, t, 80 + k).r(0, w, 0).t(x, -0.004, z) for k, (l, t, w, x, z) in enumerate(((1.30, 0.12, 2, -0.72, 0.46), (0.86, 0.13, -4, 0.98, 0.475), (0.80, 0.12, 90, 1.44, 0.03), (2.60, 0.13, 180, 0.0, -0.475), (0.80, 0.11, -90, -1.45, 0.0)))), M())
    x0 = -0.42; T = bahn(lambda u, v: np.stack([x0 + (u - 0.5) * 0.52, 1.318 + 0.004 * np.sin(u * 9), -0.42 + 0.86 * v], -1), je(voll=8, pc=2, q=1), je(voll=8, pc=2, q=1), LAPIS, (0, 1, 0), False); a += T if nah() else M(); a.tuch(fahnennetz(0.52, 0.52, LAPIS, 77).t(x0, 1.316, 0.455), 0.022, 3, (0, 0, 1), 1.316); an_mass(a, (-1.48, -0.02, -0.53), (1.48, 1.33, 0.63))


'''+s[j:]
open(p,'w').write(s)
