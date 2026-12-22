import sys; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt','/tmp/claude-0/s/770833075347/scratchpad/bau2_wesen/stage/Quelle']
import numpy as np, stage, wteile, wesen as WE, k_wesen, k_wesen_skorpion, k_wesen_geist
from collections import Counter
for n in sys.argv[1:]:
    n,_,an=n.partition(':'); w=wteile.REG[n]['fn'](); P=[];N=[];U=[];F=[];FG=[];o=0
    for i,p in enumerate(w.teile):
        m=p['m']; P.append(m.P); N.append(m.N); U.append(m.P[:,:2]*0+[i*.01,0]); F.append(m.F+o); FG+= [i]*len(m.F); o+=len(m.P)
    P,N,U,F=map(np.concatenate,(P,N,U,F)); FG=np.array(FG); q=float(an or w.qteil); T=w.qauswahl(P/w.gr,N,U,F,FG,int(q*w.tri[1])); gr=np.array([np.linalg.norm(np.ptp(p['m'].P,axis=0)) for p in w.teile])
    print(n,'anteil',q,'Teile',len(T),'weg',len(w.qweg),'von',len(w.teile),'größtes weg',round(max(gr[w.qweg],default=0),3),'weg nach Knochen/Dreiecken',Counter((p['m'].tris) for i,p in enumerate(w.teile) if i in set(w.qweg)).most_common(8), 'bleibt',Counter((p['m'].tris) for i,p in enumerate(w.teile) if i not in set(w.qweg)).most_common(8),flush=True)
