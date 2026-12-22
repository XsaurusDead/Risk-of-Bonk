import sys,time; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt','/tmp/claude-0/s/770833075347/scratchpad/bau2_wesen/stage/Quelle']
import stage, wteile, numpy as np, k_wesen, k_wesen_skorpion, k_wesen_geist
for n in sys.argv[1:]:
    t=time.time(); w=wteile.REG[n]['fn'](); T=[p['m'].tris for p in w.teile]; k=set(getattr(w,'klein',[])); P=np.concatenate([p['m'].P for p in w.teile]); print(n,'Teile',len(T),'Dreiecke',sum(T),'ohne kleine',sum(x for i,x in enumerate(T) if i not in k),'größte',sorted(T)[-6:],'Formen',{g.name:len(g.Q) for g in w.gruppen.values()},'Kasten Teile',P.min(0).round(2),P.max(0).round(2),{k:round(float(c['t'][-1]),2) for k,c in w.clips.items()},round(time.time()-t,1),'s Knochen',len(w.K), flush=True)
    if '-v' in sys.argv or 1:
        from collections import Counter; C=Counter(T); print('   ', sorted(((k*v,k,v) for k,v in C.items()),reverse=True)[:14])
