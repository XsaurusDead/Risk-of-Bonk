"""Grobe Vorschau ohne Browser und ohne Sperre (ein Kern): skizze.py Bild Spalten Kante 'Name:art[@x,y,z]' …; Rückseiten bleiben dunkelrot."""
import os,sys
os.environ['NUMBA_NUM_THREADS']='1'
import pickle,time,zlib,numpy as np,glob,importlib
W='/home/user/Risk-of-Bonk/stages/werkstatt'; ST=os.environ['ST']; sys.path[:0]=[W,ST+'/Quelle']
import stage,bau,asset,teile,ding,sdfn as S3,wesen
from bau import S,MATS
from PIL import Image,ImageDraw
for f in sorted(glob.glob(ST+'/Quelle/m_[eft]*.py')): importlib.import_module(os.path.basename(f)[:-3])
import numba as nb
@nb.njit(cache=False)
def ras(U,Z,F,V,n,tid,B,T,vorn):
    for t in range(len(F)):
        if (V[t]>0)!=vorn: continue
        a,b,c=F[t]; x0,y0,x1,y1,x2,y2=U[a,0]*n-.5,U[a,1]*n-.5,U[b,0]*n-.5,U[b,1]*n-.5,U[c,0]*n-.5,U[c,1]*n-.5; A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(A)<1e-9: continue
        for y in range(max(0,int(np.ceil(min(y0,y1,y2)))),min(n-1,int(np.floor(max(y0,y1,y2))))+1):
            for x in range(max(0,int(np.ceil(min(x0,x1,x2)))),min(n-1,int(np.floor(max(x0,x1,x2))))+1):
                u=((x1-x)*(y2-y)-(x2-x)*(y1-y))/A; v=((x2-x)*(y0-y)-(x0-x)*(y2-y))/A; w=1-u-v
                if u<-1e-9 or v<-1e-9 or w<-1e-9: continue
                z=u*Z[a]+v*Z[b]+w*Z[c]
                if z>T[y,x]: T[y,x]=z; tid[y,x]=t; B[y,x,0]=u; B[y,x,1]=v; B[y,x,2]=w
norm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9); at=wesen.stage_atlas()[0]; lin=lambda c:np.array([int(c[i:i+2],16)/255 for i in (1,3,5)])**2.2
GL={'aqua':1.0,'flamme':1.0,'fenster':0.8,'gluehen':1.0,'lila':1.0,'gruen':1.0}
def bild(q,B):
    n,_,r=q.partition(':'); art,_,bl=r.partition('@'); art=art or 'voll'; d=norm(np.array([float(x) for x in bl.split(',')]) if bl else np.array([.55,.30,1.0]))
    e=teile.REG[n]; k=dict(e['k']); k.pop('stufen',0); k.pop('fein',None); S.art=art; S.q=ding.STUFEN[art][0]; S.spar=False; S.rng=np.random.default_rng(zlib.crc32(n.encode())); a=ding.Ding(n,'','',None,'',**k); L=glob.glob(f'{S0}/bau3/vorrat/{n}_{art}_*.pkl') if art!='voll' else []; a=pickle.load(open(L[0],'rb'))[1] if L else (e['fn'](a),a)[1]; m=a.ganz(); P,F=m.P,m.F
    x=norm(np.cross([0,1,0],d)); y=np.cross(d,x); G=np.stack([P@x,P@y,P@d],1); lo,hi=G.min(0),G.max(0); sc=.94/max((hi-lo)[:2]); uv=np.c_[(G[:,0]-(lo[0]+hi[0])/2)*sc+.5,.5-(G[:,1]-(lo[1]+hi[1])/2)*sc]
    fn=np.cross(G[F[:,1]]-G[F[:,0]],G[F[:,2]]-G[F[:,0]])[:,2]; o=np.argsort(G[:,2][F].mean(1)); f=F[o]; K=np.asarray(m.K)[o]; fn=fn[o]; tid=np.full((B,B),-1,np.int64); BB=np.zeros((B,B,3),np.float32); T=np.full((B,B),-1e9); ras(uv,G[:,2],f.astype(np.int64),fn,B,tid,BB,T,True); T+=.012*(hi-lo).max()/4; ras(uv,G[:,2],f.astype(np.int64),fn,B,tid,BB,T,False)
    yy,xx=np.where(tid>=0); t=tid[yy,xx]; b=np.clip(BB[yy,xx],0,1)[...,None]; k=f[t]; ip=lambda Q:(b*Q[k]).sum(1); nn=norm(ip(m.N)); L=norm(np.array([.5,.9,.6])); li=.34+.18*nn[:,1:2]+.95*np.clip(nn@L,0,1)[:,None]; kk=K[t]; c=ip(np.clip(m.C,0,1.6)); at_=np.isin(kk,[MATS.index('atlas')]); c[at_]*=wesen.probe(at,ip(m.U)[at_])**2.2*1.15; g=np.array([GL.get(z,0) for z in MATS])[kk][:,None]; c=c*(li*(1-g)+g*1.1); c[fn[t]<0]=c[fn[t]<0]*.0+[.30,0,0]
    im=np.zeros((B,B,3))+lin('#5d7196'); im[yy,xx]=c; I=Image.fromarray((np.clip(im,0,1)**(1/2.2)*255).astype(np.uint8)); ImageDraw.Draw(I).text((4,3),f'{n} {art} {len(F)}',fill=(255,255,255)); return np.asarray(I)
S0='/tmp/claude-0/s/770833075347/scratchpad'; sp,B=int(sys.argv[2]),int(sys.argv[3]); bil=[]
for q in sys.argv[4:]:
    try: bil.append(bild(q,B))
    except Exception as x: print(q,repr(x)[:300]); bil.append(np.zeros((B,B,3),np.uint8))
while len(bil)%sp: bil.append(bil[0]*0)
Image.fromarray(np.concatenate([np.concatenate(bil[i:i+sp],1) for i in range(0,len(bil),sp)],0)).save(f'/tmp/claude-0/s/770833075347/scratchpad/outh/e_sk_{sys.argv[1]}.png'); print('fertig',sys.argv[1])
