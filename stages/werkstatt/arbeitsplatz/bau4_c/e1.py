import re
def ers(s,a,b,n=1):
    assert s.count(a)>=1,('fehlt',a[:90]); 
    if n: assert s.count(a)==n,('Anzahl',s.count(a),a[:90])
    return s.replace(a,b)
D='/tmp/claude-0/s/770833075347/scratchpad/bau4_c/neu/'
s=open(D+'m_natur.py').read()
s=ers(s,"N = [a.fest] + [w['m'] for w in a.wiegt] + [p['m'] for p in a.teile if p['mo'] is None or p['mo'].kind in ('starr', 'flackern')];","N = [a.fest] + [w['m'] for w in a.wiegt] + [w['m'] for w in a.tuecher] + [p['m'] for p in a.teile if p['mo'] is None or p['mo'].kind in ('starr', 'flackern')];")
# Palmen: sparsame Fassung für Gruppen
s=ers(s,"hub=1.0, dichte=36, pcd=12):\n    g = rng(seed); a += palmstamm(P, r0, r1, seed); top = A(*P[-1]); nn = je(voll=n, pc=max(8, int(n * 0.75)), q=max(6, int(n * 0.55)), pcf=max(5, n // 2), qf=max(4, n // 3));","hub=1.0, dichte=36, pcd=12, hain=False):\n    g = rng(seed); a += palmstamm(P, r0, r1, seed); top = A(*P[-1]); nn = je(voll=n, pc=max(8, int(n * (0.62 if hain else 0.75))), q=max(6, int(n * 0.55)), pcf=5 if hain else max(5, n // 2), qf=4 if hain else max(4, n // 3));")
s=ers(s,"d = je(voll=7, pc=3); M3[0] = M3[0] + wedelnetz([(top - A(0, 0.10, 0), i * TAU / d + 0.3, -28 - g.uniform(0, 14), R * 0.62, 0.95, 0.0) for i in range(d)], seed + 9, DUERR)","d = je(voll=7, pc=3); M3[0] = M3[0] + wedelnetz([(top - A(0, 0.10, 0), i * TAU / d + 0.3, -28 - g.uniform(0, 14), R * 0.62, 0.95, 0.0) for i in range(d)], seed + 9, DUERR, pcd=6 if hain else 10)")
s=ers(s,"dichte=26, pcd=8)","dichte=26, pcd=8, hain=True)",3)
s=ers(s,"for i, (x, z, s) in enumerate(((0.75, -0.65, 0.85), (-0.75, 0.55, 0.95), (1.05, 1.55, 0.75), (-0.05, 1.05, 0.7))): a.wiege(","for i, (x, z, s) in enumerate(((0.75, -0.65, 0.85), (-0.75, 0.55, 0.95), (1.05, 1.55, 0.75), (-0.05, 1.05, 0.7))[:je(voll=4, pc=3, q=3, pcf=1, qf=0)]): a.wiege(")
s=ers(s,"(-0.95, 0.03, -1.05), (1.2, 0.04, 0.15)], 0.55, 60)","(-0.95, 0.03, -1.05), (1.2, 0.04, 0.15)][:je(voll=5, pc=4, q=3)], 0.55, 60, je(voll=16, pc=12, q=16))")
# Zapfen dürfen in pc weniger Ringe haben
s=ers(s,"ny = max(2, int(je(voll=ny * fein, pc=8, q=4, pcf=3, qf=2)));","ny = max(2, int(je(voll=ny * fein, pc=8 if fein > 0.6 else 5, q=4 if fein > 0.6 else 3, pcf=3, qf=2)));")
# Sandhaufen: Maße
s=ers(s,"p = (0.05 * i, 2.4, 0); a.teil(koerner(je(voll=16, pc=5, q=2), (0.05, 0.32, 0.05)","p = (0.05 * i, 2.22, 0); a.teil(koerner(je(voll=16, pc=5, q=2), (0.05, 0.27, 0.05)")
i=s.index("def sandhaufen(a):"); j=s.index("@modell('Sandfall'"); blk=s[i:j]
blk=ers(blk,"        for i in range(3): p = (0.05 * i, 2.22","    an_mass(a, (-1.30, -0.12, -1.19), (1.30, 1.10, 1.19))\n    if nah():\n        for i in range(3): p = (0.05 * i, 2.22"); s=s[:i]+blk+s[j:]
# Staub: geballte, flache Wolke mit Körnern statt Kugeln
i=s.index("def staub(r, seed=1, c='#cfa468'):"); j=s.index("@modell('Treibsand'")
s=s[:i]+'''def staub(r, seed=1, c='#dcb074'):
    """Staubschwade: flacher, geballter Körper mit ausgefranstem, verwehtem Rand und losen Körnern."""
    g = rng(seed); m = kugel(1.0, je(voll=30, pc=11, q=7, pcf=5, qf=4) / S.q, 'sand', '#ffffff').kopie(); D = norm(m.P); w = np.arctan2(D[:, 2], D[:, 0]); o = g.uniform(0, 9, 3); ph = g.uniform(0, TAU, 3)
    b = 1 - np.abs(rauschen(D * 1.0 + o, 2.1, seed, 2)); f = 0.62 + 0.62 * b ** 2.2 + 0.16 * np.cos(3 * w + ph[0] + 2.2 * D[:, 1]) * (1 - np.abs(D[:, 1])) + (0.10 * (1 - np.abs(rauschen(D + o, 5.0, seed + 1, 2))) ** 3 if S.art == 'voll' else 0); y = D[:, 1]
    dr = 0.55 * np.clip(y + 0.3, 0, 1); co, si = np.cos(dr), np.sin(dr); P = np.stack([(D[:, 0] * co - D[:, 2] * si) * f * 1.12, np.where(y > 0, y * f * 0.66, y * f * 0.30) + 0.10 * np.cos(2 * w + ph[1]) * (1 - y ** 2), (D[:, 0] * si + D[:, 2] * co) * f * 1.12], 1) * r; m.P = P; N = normalen(P, m.F); m.N = N if (N * D).sum() > 0 else -N
    m.C = rampe(['#a87848', c, '#ffeccc'], np.clip(0.42 + 0.42 * y + 0.55 * (f - 1.0), 0, 1)); z = je(voll=26, pc=7, q=2, pcf=0, qf=0)
    if z: v = g.uniform(0, TAU, z); q = r * g.uniform(0.9, 1.45, z); m = m + viele(kristall(1.0, 2.2, je(voll=5, pc=4, q=3), 'atlas', '#ffffff'), np.stack([np.cos(v) * q, r * g.uniform(-0.15, 0.75, z), np.sin(v) * q], 1), achsen(np.stack([-np.sin(v), 0.5 + 0 * v, np.cos(v)], 1)), r * g.uniform(0.045, 0.10, z), rampe(['#c08a50', '#ffe6b8'], g.uniform(0, 1, z)))
    return m


'''+s[j:]
# Sandwirbel neu: fast geschlossener Trichter aus überlappenden Spiralschleiern
i=s.index("@modell('Sandwirbel'"); 
s=s[:i]+'''@modell('Sandwirbel', 'Sandteufel', G, 'SG_Sandwirbel', stufen=2, ao=0.3, note='Trichter aus überlappenden Spiralschleiern, innen gegenläufig, Kiesel und Körner kreisen, Staub steigt auf')
def sandwirbel(a):
    H = 3.45; mitte = lambda s: np.stack([0.11 * np.sin(s * 4.0), 0 * s, 0.08 * np.sin(s * 5.2)], -1); rad = lambda s, r0, r1: r0 + (r1 - r0) * s ** 1.55 + 0.10 * np.exp(-s / 0.05)
    def schleier(n, seed, r0, r1, wind, deck, lippe, dy=0.0, farben=('#a86c38', '#dca868', '#fff0cc')):
        """n Schleier, jeder ein schräg aufsteigendes Band; deck = Bandhöhe je Ganghöhe (über 1 überlappt), Oberkante franst als Lippe nach außen."""
        g = rng(seed); k = je(voll=72, pc=15, q=9, pcf=6, qf=5); q = je(voll=8, pc=3, q=2, pcf=1, qf=1); t = np.linspace(0, 1, k + 1)[:, None]; v = np.linspace(0, 1, q + 1)[None]; out = M(); gang = H * TAU / wind / n
        for i in range(n):
            w0 = i * TAU / n + g.uniform(-0.12, 0.12); ph = g.uniform(0, TAU, 4); b = gang * deck * (0.55 + 0.6 * t) * np.sin(np.pi * np.clip(t * 0.90 + 0.07, 0, 1)) ** 0.55; fr = (0.10 * np.sin(t * 31 + ph[0]) + 0.06 * np.sin(t * 57 + ph[1])) * (S.art == 'voll') + 0.10 * np.sin(t * 13 + ph[2]); y = np.clip(H * (0.01 + 0.93 * t) + b * (v - 0.4 + fr * v ** 2), 0.0, H * 1.02); s = y / H; w = w0 + wind * t + 0.25 * v
            R = rad(s, r0, r1) * (1 + 0.05 * np.sin(5 * t + ph[3])) + lippe * (0.25 + s) * v ** 2.5 - 0.35 * lippe * (1 - v) ** 2 + 0.012 * np.sin(v * 21 + 6 * t) * (S.art == 'voll'); P = mitte(s) + np.stack([np.cos(w) * R, y + dy, np.sin(w) * R], -1); Pn = P.reshape(-1, 3); F = bau._gitter(k + 1, q + 1); N = normalen(Pn, F); D = np.stack([np.cos(w), 0 * w, np.sin(w)], -1).reshape(-1, 3)
            if (N * D).sum() < 0: F = F[:, ::-1]; N = -N
            C = rampe(list(farben), np.clip(0.12 + 0.30 * s + 0.50 * v ** 1.5 + 0.10 * np.sin(v * 17 + 9 * t + ph[0]), 0, 1).reshape(-1)); U = uv('sand', (w * 0.55 + 0 * v).reshape(-1), np.broadcast_to(v * STREIFEN['sand'][3] * 0.96, w.shape).reshape(-1), None); out = out + M(np.vstack([Pn, Pn]), np.vstack([N, -N]), np.tile(U, (2, 1)), np.vstack([C, C * [0.62, 0.55, 0.50]]), None, np.vstack([F, F[:, ::-1] + len(Pn)]))
        return out
    a.teil(schleier(je(voll=6, pc=5, q=4, pcf=3, qf=3), 180, 0.10, 1.02, 7.4, je(voll=0.86, pc=0.90, q=1.0, pcf=1.1, qf=1.1), 0.13, 0.04), (0, 0, 0), Motion('starr', spin=6, bob=0.05, bob_c=2)); g = rng(181)
    if nah():
        a.teil(schleier(je(voll=4, pc=3, q=2), 182, 0.05, 0.66, 9.5, 1.0, 0.08, 0.02, ('#7c4c28', '#c08c50', '#e8c48c')), (0, 0, 0), Motion('starr', spin=10, bob=0.04, bob_c=3))
        for j, (z, k, r_) in enumerate(((je(voll=46, pc=14, q=5), 4, (0.020, 0.050)), (je(voll=130, pc=26, q=6), 7, (0.010, 0.020)))):   # Kiesel und feine Körner auf Kreisbahnen
            w = g.uniform(0, TAU, z); s = g.uniform(0.02, 1.0, z); R = rad(s, 0.10, 1.02) + g.uniform(0.10, 0.30, z); a.teil(viele(kristall(1.0, (1.5, 3.4)[j], je(voll=(6, 4)[j], pc=(4, 3)[j], q=3), 'atlas', '#ffffff'), mitte(s) + np.stack([np.cos(w) * R, 0.06 + H * s, np.sin(w) * R], 1), achsen(g.normal(0, 1, (z, 3)) if j == 0 else np.stack([-np.sin(w), 0.25 + 0 * w, np.cos(w)], 1)), g.uniform(*r_, z), rampe([('#8a5230', '#d8a468'), ('#d8a868', '#fff0cc')][j], g.uniform(0, 1, z))), (0, 0, 0), Motion('starr', spin=k, bob=0.12, bob_c=2 + j, ph=0.4 * j))
    a += wehenkreis(0.12, 1.1, 0.16, 183) if nah() else M()
    for i in range(je(voll=5, pc=4, q=3, pcf=0, qf=0)): w = i * 2.2; p = (0.50 * np.cos(w), 0.16, 0.50 * np.sin(w)); a.teil(staub(0.24, 185 + i).t(*p), p, Motion('dampf', bob=0.55, bob_c=3, smax=1.3, ph=i / 5))
'''
open(D+'m_natur.py','w').write(s)
