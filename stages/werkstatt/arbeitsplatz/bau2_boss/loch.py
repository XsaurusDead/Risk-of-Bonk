import sys,os
os.environ['NUMBA_NUM_THREADS']='1'; sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import numpy as np,stage,wteile,wesen,importlib; importlib.import_module('k_boss'); importlib.import_module('k_boss_riese')
from PIL import Image
from natur import norm
n,d,ce,r,out=sys.argv[1],[float(x) for x in sys.argv[2].split(',')],np.array([float(x) for x in sys.argv[3].split(',')]),float(sys.argv[4]),sys.argv[5]
w=wteile.REG[n]['fn'](); w.netz(); w.abwickeln(); PG=np.zeros(len(w.V),int); PG[w.F.ravel()]=np.repeat(w.FG,3)
Fs=wesen.vereinfachen(w._warp(w.V)/w.gr,w.N,w.UV,w.F,w.tri[0]); Z=[]
d=norm(np.array(d)); x=norm(np.cross([0,1,0],d)); y=np.cross(d,x); W=700
rng=np.random.default_rng(3); fa=rng.uniform(.35,1,(len(w.teile)+1000,3))
V0=w.V.copy(); V1=V0-norm(w.N)*w.versenkt()[0][:,None]; V1=w.unterschieben(V1.copy(),norm(w.N),Fs,np.arange(len(V0))); print(w.zeit)
for F,VV in ((Fs,V0),(Fs,V1)):
    w.V=VV; Q=(w.V-ce); X=Q@x/r*.5+.5; Y=.5-Q@y/r*.5; D=Q@d; P=np.c_[X,Y]; im=np.zeros((W,W,3)); zb=np.full((W,W),-1e9); fn=np.cross(w.V[F[:,1]]-w.V[F[:,0]],w.V[F[:,2]]-w.V[F[:,0]]); v=(fn@d>0); G=F[v]; fn=norm(fn[v])
    for t,nn in zip(G,fn):
        q=P[t]*W; lo=np.floor(q.min(0)).astype(int).clip(0,W-1); hi=np.ceil(q.max(0)).astype(int).clip(0,W-1)
        if (hi<=lo).any() or q.max()<0 or q.min(0).max()>W: continue
        gx,gy=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); a,b,c=q; de=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(de)<1e-9: continue
        l1=((gx-a[0])*(c[1]-a[1])-(c[0]-a[0])*(gy-a[1]))/de; l2=((b[0]-a[0])*(gy-a[1])-(gx-a[0])*(b[1]-a[1]))/de; m=(l1>=0)&(l2>=0)&(l1+l2<=1); z=D[t[0]]*(1-l1-l2)+D[t[1]]*l1+D[t[2]]*l2; s=zb[gy,gx]; m&=z>s; s[m]=z[m]; zb[gy,gx]=s
        g=PG[t[0]]; im[gy[m],gx[m]]=((1,.1,.1) if g<1000 else fa[g-1000]*(.55,.75,1))*np.array(.5+.5*max(0,nn@norm(np.array([.4,.8,.5]))))
    Z.append(im)
Image.fromarray((np.concatenate(Z,1)*255).clip(0,255).astype(np.uint8)).save(out)
