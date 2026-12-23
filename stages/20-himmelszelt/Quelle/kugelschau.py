"""kugelschau.py – Texturen auf Kugeln ansehen"""
import numpy as np, sys; from PIL import Image; from scipy.ndimage import map_coordinates; Z='/tmp/claude-0/s/770833075347/scratchpad/himmel/probe/'
def kugel(T,N=460,dreh=0.0,sonne=(-0.6,0.35,0.72),norm=False):
    y,x=np.mgrid[1:-1:N*1j,-1:1:N*1j]; r2=x*x+y*y; z=np.sqrt(np.clip(1-r2,0,1)); H,W=T.shape[:2]; lon=(np.arctan2(z,x)+dreh)%(2*np.pi); la=np.arcsin(np.clip(y,-1,1)); u=lon/(2*np.pi)*W-0.5; v=(0.5-la/np.pi)*H-0.5
    C=np.stack([map_coordinates(T[...,i],[v,u],order=1,mode='grid-wrap') for i in range(3)],-1); s=np.array(sonne)/np.linalg.norm(sonne); n=np.stack([x,y,z],-1)
    if norm: e=np.stack([-np.sin(lon-dreh),0*x,np.cos(lon-dreh)],-1); o=np.cross(n,e); a=1-2*C[...,1:2]; b=1-2*C[...,2:3]; n=n+e*(a*1.0)-o*(b*1.0); n/=np.linalg.norm(n,axis=-1,keepdims=True); C=np.repeat(C[...,:1],3,-1)*np.array((1,0.97,0.9))
    l=np.clip((n@s)*1.15+0.03,0,1)[...,None]; return np.where((r2<1)[...,None],C*l,0.03)
B=[]
for n in 'mond gas1 gas2 gestein ozean lava'.split():
    T=np.load(Z+'g_'+n+'.npy').astype(np.float32); I=kugel(T,dreh=0 if n=='mond' else 1.2,norm=n=='mond',sonne=(-0.35,0.2,0.9) if n=='mond' else (-0.6,0.35,0.72))
    if n=='lava': I=np.maximum(I,kugel(T,dreh=1.2,sonne=(0,0,1))*(T[...,0].max()>0)*0.9*(kugel(T,dreh=1.2,sonne=(0,0,1))[...,0:1]>0.5))
    B.append(I)
I=np.vstack([np.hstack(B[:3]),np.hstack(B[3:])]); Image.fromarray((np.clip(I,0,1)*255).astype(np.uint8)).save(Z+'kugeln.jpg',quality=92)
