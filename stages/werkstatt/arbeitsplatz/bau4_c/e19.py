D='/tmp/claude-0/s/770833075347/scratchpad/bau4_c/neu/'
p=D+'m_natur.py'; s=open(p).read()
i=s.index("            i = bau.MATS.index('dunst'); L = [(m, m.K == i)"); j=s.index("            return r\n",i)
s=s[:i]+'''            i = bau.MATS.index('dunst'); weg = []
            def teil_(m, q): u, f_ = np.unique(m.F[q], return_inverse=True); return M(m.P[u], m.N[u], m.U[u], m.C[u], m.G[u], f_.reshape(-1, 3), m.K[q])
            for d, n in [(s.__dict__, 'fest')] + [(t, 'm') for t in s.teile + s.tuecher + s.wiegt]:
                m = d[n]; q = m.K == i
                if len(m.F) and q.any(): weg.append((d, n, teil_(m, q), q.all())); d[n] = teil_(m, ~q) if not q.all() else m; m.F = m.F[~q] if q.all() else m.F; m.K = m.K[~q] if q.all() else m.K
            r = alt(s, *a, **k)
            for d, n, m, ganz_ in weg: d[n] = m if ganz_ else d[n] + m
'''+s[j:]
open(p,'w').write(s)
