import sys; B='/tmp/claude-0/s/770833075347/scratchpad/bau2_wesen'; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',B+'/stage/Quelle']
import importlib.util, numpy as np, stage, wteile, k_wesen, k_wesen_skorpion, k_wesen_geist
arg=sys.argv[1:]; sys.argv=['b']; sp=importlib.util.spec_from_file_location('boden','/tmp/claude-0/s/770833075347/scratchpad/tools/boden.py'); bo=importlib.util.module_from_spec(sp); sp.loader.exec_module(bo)
for a in arg:
    n,*cl=a.split(':'); j,acc=bo.lade(f'{B}/kreaturen/{n}Quest.glb'); w=wteile.REG[n]['fn'](); at=j['meshes'][0]['primitives'][0]['attributes']; V=acc(at['POSITION'])*w.mal; J=acc(at['JOINTS_0']).astype(int); W=acc(at['WEIGHTS_0']); W/=W.sum(1,keepdims=True)
    w.V=V; w.F=np.arange(len(V)//3*3).reshape(-1,3); w.FG=np.zeros(len(w.F),int); w.haut_gewichte=lambda P,G,UVidx=None:(J,W); w.federn(); [w.am_boden(*x) for x in getattr(w,'boden',[])]
    for k,c in w.clips.items():
        if cl and k not in cl: continue
        R,T=w.welt(c); o=[]
        for i in range(len(c['t'])):
            A=np.stack([R[b][i] for b in w.K]); t=np.stack([T[b][i]-R[b][i]@w.P[b] for b in w.K]); y=np.einsum('nk,nkj,nj->n',W,A[J][:,:,1,:],V)+np.einsum('nk,nk->n',W,t[J][:,:,1]); m=y.argmin(); o.append((y[m],w.K[J[m][W[m].argmax()]]))
        s=min(o); print(f"{n} {k:8s} min {s[0]:+.3f} bei {c['t'][o.index(s)]:.2f} ({s[1]})  Ende {o[-1][0]:+.3f}  Anfang {o[0][0]:+.3f} | "+(' '.join(f'{v:+.2f}{b if v<-.06 else ""}' for v,b in o) if cl else ''))
