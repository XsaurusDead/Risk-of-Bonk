"""lochbild.py <Bild> <Spalten> Name:art@x,y,z …  rot = Loch"""
import sys,os,zlib
sys.path[:0]=['/home/user/Risk-of-Bonk/stages/werkstatt',os.environ['ST']+'/Quelle']
import stage,bau,ding,teile,m_lager,m_lager2,m_lager3; import numpy as np; from bau import S; from PIL import Image,ImageDraw
from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
nz=lambda v:v/np.linalg.norm(v); B=520; Z=[]
for q in sys.argv[3:]:
    n,_,d=q.partition('@'); n,art=n.split(':'); d=nz(np.array([float(x) for x in d.split(',')])); e=teile.REG[n]; k=dict(e['k']); k.pop('stufen',0); k.pop('fein',None); S.art=art; S.q=ding.STUFEN[art][0]; S.spar=False; S.rng=np.random.default_rng(zlib.crc32(n.encode())); a=ding.Ding(n,'','',None,'',**k); e['fn'](a)
    N=[m for m in a.netze() if len(m.F)]; V=np.concatenate([m.P[m.F] for m in N]); C=np.concatenate([m.C[m.F].mean(1) for m in N]); lo,hi=V.reshape(-1,3).min(0),V.reshape(-1,3).max(0); c=(lo+hi)/2; r=np.linalg.norm(hi-lo)/2; fn=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]); fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12)
    x=nz(np.cross([0,1,0],d)); y=np.cross(d,x); g=np.linspace(-.9*r,.9*r,B)*float(os.environ.get("ZO","1")); Y,X=np.meshgrid(-g,g,indexing='ij'); O=(c+X.reshape(-1,1)*x+Y.reshape(-1,1)*y+d*3*r).astype(np.float32); D=np.tile(-d,(len(O),1)).astype(np.float32); vo=np.flatnonzero(fn@d>0)
    s1=rtcs.EmbreeScene(); TriangleMesh(s1,V.astype(np.float32)); s2=rtcs.EmbreeScene(); TriangleMesh(s2,V[vo].astype(np.float32)); t=s1.run(O,D); ta=s1.run(O,D,query='DISTANCE'); u=s2.run(O,D); ub=s2.run(O,D,query='DISTANCE'); im=np.tile(np.array([.12,.18,.32]),(len(O),1)); h=u>=0; T=vo[u[h]]; im[h]=C[T]*(.35+.8*np.clip(fn[T]@nz(np.array([.5,.9,.6])),0,1))[:,None]; l=(t>=0)&(fn[t]@d<0)&(ub>ta+.05*r); im[l]=[.9,0,0]; I=Image.fromarray((np.clip(im,0,1)**(1/2.2)*255).astype(np.uint8).reshape(B,B,3)); ImageDraw.Draw(I).text((4,3),q,fill=(255,255,255)); Z.append(np.asarray(I))
sp=int(sys.argv[2])
while len(Z)%sp: Z.append(Z[0]*0)
Image.fromarray(np.concatenate([np.concatenate(Z[i:i+sp],1) for i in range(0,len(Z),sp)],0)).save(f"{os.environ['S0']}/bau2_lager/lo_{sys.argv[1]}.png")
