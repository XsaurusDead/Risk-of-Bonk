"""atlas.py – alle Wolken in voller Auflösung in zwei Bilder: wolken_a.jpg = Licht von [rechts, links, oben], wolken_b.jpg = [vorn, hinten, Deckung]"""
import numpy as np, time, json
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
from wolken import satz, wolke, D
P=satz(); A=np.zeros((2048,4096,3),np.float32); B=np.zeros((2048,4096,3),np.float32); T={}
for n,(x,y,w,h,b,sd) in P.items():
    t=time.time(); q=0.62 if n=='CB' else 1.0; C=wolke(b,w,h,q,sd)
    if q!=1.0: C=np.clip(zoom(C,(h/C.shape[0],w/C.shape[1],1),order=3),0,1)
    al=C[...,6]; L=C[...,:5].copy(); W=al.copy(); aus=L*al[...,None]
    for s in (3,12,48,160):   # Licht über den Rand hinaus fortsetzen, damit beim Verkleinern kein dunkler Saum entsteht
        g=gaussian_filter(al,s)+1e-6; f=np.stack([gaussian_filter(L[...,i]*al,s)/g for i in range(5)],-1); k=np.clip(1-W*4,0,1)[...,None]; 
        aus=np.where(W[...,None]<0.02,f,aus) if s==3 else np.where((W[...,None]<0.02)&(gaussian_filter(al,s/4)[...,None]<0.002),f,aus); 
    L=np.where(al[...,None]>=0.02,L,aus); 
    A[y:y+h,x:x+w]=L[...,:3]; B[y:y+h,x:x+w,:2]=L[...,3:5]; B[y:y+h,x:x+w,2]=al; zi=np.argwhere(al>0.03); T[n]=[x/4096,y/2048,w/4096,h/2048]+[round(float(v),4) for v in (zi[:,1].min()/w,zi[:,0].min()/h,zi[:,1].max()/w,zi[:,0].max()/h)]; print(n,round(time.time()-t,1),flush=True)
np.savez_compressed(D+'/probe/atlas.npz',A=A.astype(np.float16),B=B.astype(np.float16)); json.dump(T,open(D+'/probe/atlas.json','w'))
