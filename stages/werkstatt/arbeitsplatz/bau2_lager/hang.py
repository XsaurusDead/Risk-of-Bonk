import sys,os,zlib
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,bau,ding,teile,m_lager3; import numpy as np; from bau import S
from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
S.art=sys.argv[1]; S.q=ding.STUFEN[S.art][0]; S.spar=False; S.rng=np.random.default_rng(1)
L_=[]; o=m_lager3.muenzchen; ech=m_lager3.nach_oben; H=[]
m_lager3.nach_oben=lambda m:(H.append(ech(m)),H[-1])[1]
def mz(g,r=.03):
    m=o(g,r); L_.append(m); return m
m_lager3.muenzchen=mz
a=ding.Ding('x','','',None,''); T=[]; ot=bau.M.t
def t(s,x=0,y=0,z=0):
    r=ot(s,x,y,z)
    if len(s.P)<60 and np.hypot(x,z)<.82 and np.abs(s.P).max()<.13: T.append((x,y,z))
    return r
bau.M.t=t; teile.REG['Schatzhaufen']['fn'](a); bau.M.t=ot; h=H[0]; sc=rtcs.EmbreeScene(); TriangleMesh(sc,h.P[h.F].astype(np.float32)); T=np.array(T,float); Q=T.copy(); Q[:,1]=2
d=sc.run(Q.astype(np.float32),np.tile(np.float32([0,-1,0]),(len(Q),1)),query='DISTANCE'); y=2-d; f=T[:,1]-y; x,z=T[:,0],T[:,2]; r=np.hypot(x,z)
print(len(T)); 
for a0,b0 in ((0,.2),(.2,.4),(.4,.6),(.6,.8)):
    for vorn in (1,0): k=(r>=a0)&(r<b0)&((z>0)==bool(vorn)); print(a0,'vorn' if vorn else 'hinten',k.sum(),'Höhe über Hang min/mittel',np.round([f[k].min(),f[k].mean()],3), 'versenkt',(f[k]<0).sum())
