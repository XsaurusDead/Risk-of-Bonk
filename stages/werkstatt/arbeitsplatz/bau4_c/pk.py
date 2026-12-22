import sys; sys.argv=['x']; exec(open('/tmp/claude-0/s/770833075347/scratchpad/bau4_c/mass.py').read().split("nur=[")[0])
from wueste import *; import m_natur as N, m_lager as L; from m_lager import seg as _seg
D={"lampe.3":lambda:L.haengelampe(.3),"lampe.56":lambda:L.haengelampe(.56),"strebe":lambda:rohr([(0,0,0),(0,1,0)],.01,_seg(7,3,3)),"dreh8":lambda:dreh([(1*.95,-.30),(1.1,-.28),(.8,-.17),(.3,-.05),(.1,0)],_seg(24,8,6),"metall",GOLD,1.0,hart=40,laengs=False),"seil":lambda:L.seil([(0,0,0),(0,1,0)],.01)}
for k,f in D.items():
    r=[]
    for a in ('voll','pc','q','pcf','qf'):
        S.art=a; S.q=ding.STUFEN[a][0]; S.spar=False; S.rng=np.random.default_rng(1)
        try: r.append(len(f().F))
        except Exception as e: r.append(repr(e)[:50])
    print(f'{k:22s}',*r)
