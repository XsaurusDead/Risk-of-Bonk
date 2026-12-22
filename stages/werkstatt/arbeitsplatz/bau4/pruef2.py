import sys,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/770833075347/scratchpad/bau4'); from pruef import *
for n in sys.argv[1:]:
    for st in ('pc','pcf','q','qf'):
        try: o=lies(S+f'DG_{n}_{st}.glb')
        except FileNotFoundError: continue
        R={}
        for k in o.values():
            for P,U,I,m in k:
                if U is None: continue
                s,A=streck(P,U,I); u=U[I].mean(1)
                nn=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1)/2>1e-7; vv=np.floor(U[I].mean(1)[nn][:,1]*32).astype(int)
                for b in np.unique(vv): q=vv==b; r=s[q,0]/np.maximum(s[q,1],1e-9); R.setdefault((m,b),[]).append((A[q].sum(),(A[q]*(r>5)*(s[q,0]>1e-5)).sum(),np.average(1/np.maximum(s[q,1],1e-9),weights=A[q]),np.average(1/np.maximum(s[q,0],1e-9),weights=A[q])))
        t=sum(x[0] for v in R.values() for x in v); print(n,st,' '.join(f"{m}/{b}:{sum(x[0] for x in v)/t*100:.0f}%({sum(x[1] for x in v)/sum(x[0] for x in v)*100:.0f}g)" for (m,b),v in sorted(R.items(),key=lambda q:-sum(x[1] for x in q[1]))[:7]))
