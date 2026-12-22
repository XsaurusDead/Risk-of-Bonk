"""Rückseiten zählen: erster Treffer eines Sehstrahls ist eine Rückseite -> dort sieht man im Spiel hindurch."""
import sys,os,zlib
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,bau,ding,teile,m_lager,m_lager2,m_lager3; import numpy as np; from bau import S
from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
arten=sys.argv[1].split(','); nur=sys.argv[2].split(',') if len(sys.argv)>2 else None; gr=float(os.environ.get('AB','.6'))
R=[(.55,.3,1),(-.6,.3,-1),(1,.25,.1),(-1,.25,-.1),(.3,1.2,.4),(-.5,1.0,-.6),(0,.12,1),(0,.12,-1)]; nz=lambda v:v/np.linalg.norm(v)
for n,e in teile.REG.items():
    if not e['fn'].__module__.startswith('m_lager') or nur and n not in nur: continue
    for art in arten:
        k=dict(e['k']); st=k.pop('stufen',0); k.pop('fein',None)
        if art in ('pcf','qf') and not st: continue
        S.art=art; S.q=ding.STUFEN[art][0]; S.spar=False; S.rng=np.random.default_rng(zlib.crc32(n.encode())); a=ding.Ding(n,'','',None,'',**k); e['fn'](a)
        N=[m for m in a.netze() if len(m.F)]; V=np.concatenate([m.P[m.F] for m in N]); lo,hi=V.reshape(-1,3).min(0),V.reshape(-1,3).max(0); c=(lo+hi)/2; r=np.linalg.norm(hi-lo)/2; sc=rtcs.EmbreeScene(); TriangleMesh(sc,V.astype(np.float32)); fn=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]); Z=[]
        for d in R:
            d=nz(np.array(d,float)); x=nz(np.cross([0,1,0],d)); y=np.cross(d,x); g=np.linspace(-r,r,200); A,B=np.meshgrid(g,g); O=c+A.reshape(-1,1)*x+B.reshape(-1,1)*y+d*3*r; t=sc.run(O.astype(np.float32),np.tile(-d,(len(O),1)).astype(np.float32)); h=t>=0; b=(fn[t[h]]@d)<0; D=np.tile(-d,(len(O),1)).astype(np.float32); vo=fn@d>0; s2=rtcs.EmbreeScene(); TriangleMesh(s2,V[vo].astype(np.float32)); tv=s2.run(O.astype(np.float32),D,query='DISTANCE')[h]; ta=sc.run(O.astype(np.float32),D,query='DISTANCE')[h]; b&=tv>ta+.05*r; Z.append(100*b.sum()/max(1,h.sum()))
        i=int(np.argmax(Z))
        if Z[i]>gr: print(f'{n:14s}{art:4s} schlimmste {Z[i]:5.1f} % aus {R[i]}  alle '+' '.join(f'{q:.1f}' for q in Z),flush=True)
print('Ende')
