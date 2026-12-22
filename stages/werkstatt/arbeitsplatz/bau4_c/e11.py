exec(open('e1.py').read().split("s=open(D+'m_natur.py')")[0])
p=D+'m_lager.py'; s=open(p).read()
s=ers(s,"def kiste_pc(w, h, d, seed, c):",'''def rein(m):
    """Dreiecke ohne Fläche und unbenutzte Ecken entfernen."""
    k = np.linalg.norm(np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]), axis=1) > 1e-10; u, i = np.unique(m.F[k], return_inverse=True)
    return M(m.P[u], m.N[u], m.U[u], m.C[u], m.G[u], i.reshape(-1, 3), m.K[k])
def kiste_pc(w, h, d, seed, c):''')
i=s.index('def kiste_pc'); j=s.index("    return m\n",i); s=s[:j]+"    return rein(m)\n"+s[j+len("    return m\n"):]
open(p,'w').write(s)
p=D+'m_natur.py'; s=open(p).read()
# Treibsand: Mitte über dem Boden
s=ers(s,"0.015 + 0.075 * r ** 2 + 0.034 * s * f + 0.010 * np.sin(3 * arme * w + 27 * np.log(r + 0.12)) * f * (S.art == 'voll') - 0.05 * np.exp(-(r / 0.12) ** 2)","0.046 + 0.044 * r ** 2 + 0.026 * s * f + 0.006 * np.sin(3 * arme * w + 27 * np.log(r + 0.12)) * f * (S.art == 'voll') - 0.024 * np.exp(-(r / 0.10) ** 2)")
s=ers(s,"y = m.P[:, 1] - 0.015 - 0.075 * (np.hypot(m.P[:, 0], m.P[:, 2]) / 2.3) ** 2","y = m.P[:, 1] - 0.046 - 0.044 * (np.hypot(m.P[:, 0], m.P[:, 2]) / 2.3) ** 2")
s=ers(s,"(0.62 + 0.38 * np.clip(q * 1.6, 0, 1) + 6 * np.clip(y, -0.04, 0.04))","(0.50 + 0.50 * np.clip(q * 1.8, 0, 1) + 8 * np.clip(y, -0.03, 0.03))")
s=ers(s,"a += wehenkreis(0.10, 0.36, 0.07, 101)","a += wehenkreis(0.012, 0.45, 0.07, 101)")
s=ers(s,"farben=('#c83c04', '#ff9a24', '#ffe28a')):","farben=('#8c2404', '#e06a14', '#ffb648')):")
# weiche Normalen für Sandschleier und Staub: keine schwarzen Rückseiten
s=ers(s,"out = out + M(np.vstack([Pn, Pn]), np.vstack([N, -N]), np.tile(U, (2, 1)), np.vstack([C, C * [0.74, 0.66, 0.60]])","out = out + M(np.vstack([Pn, Pn]), np.vstack([norm(N + [0, 0.45, 0]), norm([0, 1.0, 0] - 0.7 * N)]), np.tile(U, (2, 1)), np.vstack([C, C * [0.80, 0.72, 0.64]])")
s=ers(s,"out = out + M(np.vstack([P, P]), np.vstack([N, -N]), np.tile(U, (2, 1)), np.vstack([C, C * [0.78, 0.70, 0.64]])","out = out + M(np.vstack([P, P]), np.vstack([norm(N + [0, 0.5, 0]), norm([0, 1.0, 0] - 0.7 * N)]), np.tile(U, (2, 1)), np.vstack([C, C * [0.84, 0.76, 0.68]])")
open(p,'w').write(s)
