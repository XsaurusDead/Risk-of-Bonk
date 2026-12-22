exec(open('e1.py').read().split("s=open(D+'m_natur.py')")[0]); s=open(D+'m_lager.py').read()
i=s.index("m = m + rohr([(np.cos(w) * r * 0.95, -h * 0.83"); j=s.index("\n",i)
s=s[:i]+"""L = [(np.cos(w) * r * 0.95, -h * 0.83, np.sin(w) * r * 0.95), (np.cos(w) * r * 1.0, -h * 0.55, np.sin(w) * r * 1.0), (np.cos(w) * r * 0.95, -h * 0.29, np.sin(w) * r * 0.95)]; m = m + (rohr(L, h * 0.018, seg(7, 4, 3), 'metall', c, 1.0) if S.art == 'voll' else rohr(L, h * 0.021, quer=np.array([(1, 0), (-0.5, 0.87), (-0.5, -0.87)]), stoff='metall', c=c, g=1.0, zu=False))"""+s[j:]
s=ers(s,"inschrift(2.0, 0.15, 102 + s, je(voll=15, pc=8)","inschrift(2.0, 0.15, 102 + s, je(voll=15, pc=7)")
s=ers(s,"r = 0.032 * np.sqrt(np.arange(14))","r = 0.032 * np.sqrt(np.arange(14))")
s=s.replace("w = np.arange(14) * 2.4; r = 0.032 * np.sqrt(np.arange(14))","z = je(voll=14, pc=10); w = np.arange(z) * 2.4; r = 0.032 * np.sqrt(np.arange(z))").replace("achsen(g.normal(0, 0.3, (14, 3)) + [0, 1, 0]), 1.0, rampe(['#a81c30', '#e8503c', '#f0983c'], g.uniform(0, 1, 14))","achsen(g.normal(0, 0.3, (z, 3)) + [0, 1, 0]), 1.0, rampe(['#a81c30', '#e8503c', '#f0983c'], g.uniform(0, 1, z))")
s=ers(s,"[:je(voll=6, pc=5, q=3)]):\n            a.fest","[:je(voll=6, pc=4, q=2)]):\n            a.fest")
open(D+'m_lager.py','w').write(s)
