exec(open('e1.py').read().split("s=open(D+'m_natur.py')")[0]); s=open(D+'m_natur.py').read()
i=s.index("def staub(r, seed=1"); j=s.index("@modell('Treibsand'")
s=s[:i]+'''def staub(r, seed=1, farben=('#b88448', '#e8bc7c', '#fff0d0')):
    """Aufgewirbelter Sand: ineinander greifende, nach außen gerollte Schwaden mit spitz auslaufenden Enden und fliegenden Körnern."""
    g = rng(seed); k = je(voll=26, pc=7, q=5, pcf=3, qf=3); q = je(voll=7, pc=2, q=1); u = np.linspace(0, 1, k + 1)[:, None]; v = np.linspace(0, 1, q + 1)[None]; out = M()
    for j in range(je(voll=5, pc=3, q=2, pcf=1, qf=1)):
        ph = g.uniform(0, TAU, 3); sp = 1.15 + 0.35 * g.uniform(); w = j * 2.399963 + ph[0] * 0.1 + sp * 1.7 * (u - 0.5) + 0.35 * v; gl = np.sin(np.pi * np.clip(u * 0.96 + 0.02, 0, 1)) ** 0.8; R = r * (0.42 + 0.13 * j ** 0.7) * (1 + 0.45 * v ** 2 * gl + 0.25 * u) + 0.03 * r * np.sin(9 * u + ph[1]) * (S.art == 'voll'); y = r * (-0.12 + gl * (0.50 + 0.16 * np.sin(5 * u + ph[2]) + 0.07 * np.sin(19 * u + ph[1]) * (S.art == 'voll')) * (1.25 * v - 0.45 * v ** 3)); P = np.stack([np.cos(w) * R, y, np.sin(w) * R], -1).reshape(-1, 3); F = bau._gitter(k + 1, q + 1); N = normalen(P, F); D = np.stack([np.cos(w), 0 * w + 0.4, np.sin(w)], -1).reshape(-1, 3)
        if (N * D).sum() < 0: F = F[:, ::-1]; N = -N
        C = rampe(list(farben), np.clip(0.18 + 0.72 * np.broadcast_to(v, w.shape) ** 1.3 + 0.08 * np.sin(11 * u + ph[0]), 0, 1).reshape(-1)); U = uv('sand', (w * 0.3).reshape(-1), np.broadcast_to(v * STREIFEN['sand'][3] * 0.9, w.shape).reshape(-1), None); out = out + M(np.vstack([P, P]), np.vstack([N, -N]), np.tile(U, (2, 1)), np.vstack([C, C * [0.78, 0.70, 0.64]]), None, np.vstack([F, F[:, ::-1] + len(P)]))
    z = je(voll=34, pc=8, q=3, pcf=0, qf=0)
    if z: w = g.uniform(0, TAU, z); q = r * g.uniform(0.5, 1.35, z); out = out + viele(kristall(1.0, 3.0, 4, 'atlas', '#ffffff'), np.stack([np.cos(w) * q, r * g.uniform(-0.05, 0.80, z), np.sin(w) * q], 1), achsen(np.stack([-np.sin(w), 0.6 + 0 * w, np.cos(w)], 1)), r * g.uniform(0.022, 0.055, z), rampe(['#c08a50', '#ffe6b8'], g.uniform(0, 1, z)))
    return out


'''+s[j:]
open(D+'m_natur.py','w').write(s)
s=open(D+'m_lager.py').read()
s=ers(s,"((1.86, -0.35, 88, 1.45, 0.34, 0.20), (-1.88, 0.15, 93, 1.25, 0.30, 0.17), (-0.55, -1.90, 3, 1.35, 0.26, 0.19), (1.25, -1.86, -14, 0.95, 0.30, 0.15)","((1.86, -0.35, 88, 1.55, 0.40, 0.15), (-1.88, 0.15, 93, 1.35, 0.36, 0.13), (-0.55, -1.86, 3, 1.45, 0.29, 0.14), (1.25, -1.84, -10, 0.95, 0.30, 0.11)")
open(D+'m_lager.py','w').write(s)
