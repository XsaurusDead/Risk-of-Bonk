exec(open('e1.py').read().split("s=open(D+'m_natur.py')")[0]); s=open(D+'m_natur.py').read()
s=ers(s,"    for i in range(frucht if nah() else 1): M3[i % len(M3)] = M3[i % len(M3)] + datteln(top + A(0, 0.02, 0), 0.6 + i * TAU / max(1, frucht), 0.62, je(voll=30, pc=8), seed + 20 + i)","    for i in range((max(1, frucht - 1) if hain and S.art != 'voll' else frucht) if nah() else 1): M3[i % len(M3)] = M3[i % len(M3)] + datteln(top + A(0, 0.02, 0), 0.6 + i * TAU / max(1, frucht), 0.62, je(voll=30, pc=6 if hain else 8), seed + 20 + i)")
s=ers(s,"""    g = rng(seed); n = je(voll=dichte, pc=pcd, q=7, pcf=4, qf=3);""","""    if fern(): return wedelfern(L_, seed, farben, mat)
    g = rng(seed); n = je(voll=dichte, pc=pcd, q=7, pcf=4, qf=3);""")
s=ers(s,"def wedelnetz(L_,","""def wedelfern(L_, seed=1, farben=PALM, mat='laub'):
    \"\"\"Wedel für die Ferne: je eine gebogene, gekielte Fläche; die Krone bleibt dicht, statt in einzelne Fiedern zu zerfallen.\"\"\"
    g = rng(seed); t = np.array(je(pcf=(0, 0.30, 0.68, 1), qf=(0, 0.45, 1))); b = np.array(je(pcf=(0.03, 0.17, 0.15), qf=(0.05, 0.19))); z = len(t) - 1; P, C, N, U, F = [], [], [], [], []; e = 0
    for p, az, heb, l, hg, fv in L_:
        T_ = np.linspace(0, 1, 17); phi = np.radians(heb) - hg * T_ ** 1.25; d = np.stack([np.cos(az) * np.cos(phi), np.sin(phi), np.sin(az) * np.cos(phi)], 1); X = np.vstack([[0, 0, 0], np.cumsum((d[1:] + d[:-1]) / 2, 0) * l / 16]) + p; X = np.stack([np.interp(t, T_, X[:, j]) for j in range(3)], 1); se = A(-np.sin(az), 0, np.cos(az)); w = b[:, None] * l
        P += [X[:-1] - se * w - [0, 1, 0] * w * 0.55, X[:-1], X[:-1] + se * w - [0, 1, 0] * w * 0.55, X[-1:]]; r = np.arange(z - 1); a_, m_, c_ = e + r, e + z + r, e + 2 * z + r; s_ = e + 3 * z; k = np.concatenate
        F += [np.stack([a_, m_, a_ + 1], 1), np.stack([m_, m_ + 1, a_ + 1], 1), np.stack([m_, c_, m_ + 1], 1), np.stack([c_, c_ + 1, m_ + 1], 1), np.array([[e + z - 1, e + 2 * z - 1, s_], [e + 2 * z - 1, e + 3 * z - 1, s_]])]; e += 3 * z + 1
        N += [np.tile(norm(A(0, 1, 0) + q * se * 0.5), (z, 1)) for q in (-1, 0, 1)] + [np.array([[0, 1.0, 0]])]; tt = k([t[:-1]] * 3 + [[1.0]]); C.append(rampe(farben, 0.16 + fv + 0.44 * tt + g.uniform(-0.05, 0.05)) * k([np.full(z, 0.92), np.full(z, 1.05), np.full(z, 0.80), [1.0]])[:, None]); U.append(streif('blatt', (g.integers(0, 8) + 0.03 + 0.94 * tt) / 8, k([np.full(z, 0.08), np.full(z, 0.5), np.full(z, 0.92), [0.5]])))
    return M(np.vstack(P), np.vstack(N), np.vstack(U), np.clip(np.vstack(C), 0, 1), None, np.vstack(F)).stoff(mat)


def wedelnetz(L_,""")
s=ers(s,"pcf=5 if hain else max(5, n // 2), qf=4 if hain else max(4, n // 3));","pcf=6 if hain else 9, qf=6 if hain else 7);")
s=ers(s,"farben=('#a86c38', '#dca868', '#fff0cc')):","farben=('#c48c50', '#f0c484', '#fff6dc')):")
s=ers(s,"('#7c4c28', '#c08c50', '#e8c48c')","('#9c6838', '#d8a462', '#f8dcA8')")
s=ers(s,"C * [0.62, 0.55, 0.50]","C * [0.74, 0.66, 0.60]")
open(D+'m_natur.py','w').write(s)
