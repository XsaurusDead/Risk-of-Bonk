import sys; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt','/tmp/claude-0/s/770833075347/scratchpad/bau2_wesen/stage/Quelle']
import numpy as np, stage, wteile, k_wesen, k_wesen_skorpion, k_wesen_geist
w=wteile.REG['FrostLantern']['fn']()
from collections import defaultdict; D=defaultdict(list)
for i,p in enumerate(w.teile): D[(p['m'].tris,p['kn'] if not str(p['kn']).startswith('Veil') else 'Veil')].append((i,round(float(np.linalg.norm(np.ptp(p['m'].P,axis=0))),2),round(float(p['m'].P[:,1].mean()),2)))
for k,v in sorted(D.items(),key=lambda x:-x[0][0]*len(x[1])): print(k,len(v),k[0]*len(v),v[:3])
print(); P=[];N=[];U=[];F=[];FG=[];o=0
for i,p in enumerate(w.teile): m=p['m']; P.append(m.P);N.append(m.N);U.append(m.UV if hasattr(m,'UV') else m.P[:,:2]*0); F.append(m.F+o); FG+=[i]*len(m.F); o+=len(m.P)
P,N,U,F=map(np.concatenate,(P,N,U,F)); FG=np.array(FG); G=defaultdict(list)
for i,z in w.qeinzeln.items(): G[w.teile[i]['m'].tris,z].append(len(k_wesen.streng(P/w.gr,N,U,F[FG==i],z)) if z else 0)
print({k:(len(v),min(v),max(v)) for k,v in G.items()})
