D='/tmp/claude-0/s/770833075347/scratchpad/bau4_c/neu/'
def ers(s,a,b,n=1): assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
p=D+'m_lager.py'; s=open(p).read()
s=ers(s,"SCHLIFF = '#dca068'","SCHLIFF = '#f2c088'")
# q: offene Kiste mit Rand und Sand
s=ers(s,"    else: H_ = H_ + block(w - 0.03, h - 0.004, d - 0.03, seed, ton_(), 0.0, 0, 'eiche', ohne='-y', bahn=0.16, lf=True).t(0, h / 2 - 0.002, 0)\n",'''    elif offen: H_ = H_ + block(w - 0.03, h - 0.09, d - 0.03, seed, ton_(), 0.0, 0, 'eiche', ohne='-y', bahn=0.16).t(0, h / 2 - 0.045, 0) + sum((block(w - 0.03, 0.10, 0.03, seed + 1, ton_(), 0, 0, 'eiche', ohne='-x +x -y', bahn=0.12).t(0, h - 0.05, k * (z0 - 0.03)) + block(0.03, 0.10, d - 0.03, seed + 2, ton_(), 0, 0, 'eiche', ohne='-z +z -y', bahn=0.12).t(k * (x0 - 0.03), h - 0.05, 0) for k in (-1, 1)), M())
    else: H_ = H_ + block(w - 0.03, h - 0.004, d - 0.03, seed, ton_(), 0.0, 0, 'eiche', ohne='-y', bahn=0.16).t(0, h / 2 - 0.002, 0)
''')
s=ers(s,"def kantholz_(q, f, c, seed=1): return block(*q, seed, c, f, 0, 'eiche', bahn=0.12, lf=True) if f else block(*q, seed, c, 0, 0, 'eiche', bahn=0.12)",'''def kantholz_(q, f, c, seed=1):
    """Leiste fürs Spiel: Kasten, im PC-Spiel mit schräg geschnittenen Längskanten."""
    if not f: return block(*q, seed, c, 0, 0, 'eiche', bahn=0.12)
    ax = int(np.argmax(q)); b, t = [q[i] / 2 for i in range(3) if i != ax]; f = min(f, b * 0.6, t * 0.6); R = np.array([(b - f, t), (b, t - f), (b, f - t), (b - f, -t), (f - b, -t), (-b, f - t), (-b, t - f), (f - b, t)]); P, N, U, F, C, K = [], [], [], [], [], []; l = q[ax] / 2; v = 0.0; o = [i for i in range(3) if i != ax]; r = rng(seed); u0, v0 = r.uniform(0, 9), r.uniform(0, 0.1); n = 0; T = 1 + r.uniform(-0.08, 0.08)
    for i in range(8):
        a, e = R[i], R[(i + 1) % 8]; L = np.linalg.norm(e - a); no = np.array([(a - e)[1], (e - a)[0]]) / max(L, 1e-9); no = no if no @ (a + e) > 0 else -no; E_ = np.zeros((4, 3)); E_[:, ax] = [-l, l, l, -l]; E_[:, o] = [a, a, e, e]; nn = np.zeros(3); nn[o] = no; f_ = np.array([[0, 1, 2], [0, 2, 3]]); f_ = f_ if np.cross(E_[1] - E_[0], E_[2] - E_[0]) @ nn > 0 else f_[:, ::-1]; kante = i % 2 == 0
        P.append(E_); N.append(np.tile(nn, (4, 1))); U.append(uv('knochen' if kante else 'eiche', np.array([-l, l, l, -l]), np.array([0, 0, L, L]) * (1.0 if kante else 0.8) + v0 + v, u0)); C.append(np.tile(lin(SCHLIFF) if kante else lin(c) * T, (4, 1))); F.append(f_ + n); n += 4; v += L
    return M(np.concatenate(P), np.concatenate(N), np.concatenate(U), np.concatenate(C), None, np.concatenate(F))''')
open(p,'w').write(s)
