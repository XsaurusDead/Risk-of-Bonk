"""wetterbild.py – Schneekristalle (Reiter-Modell: Wachstum auf dem Sechseckgitter), Nebelschwaden (kachelbar), Tropfen"""
import numpy as np, sys, time
from numba import njit, prange
from scipy.ndimage import gaussian_filter, map_coordinates
from rauschen import perlin, worley
from zirrus import wisch, str_
from wolken import Z
from PIL import Image
@njit(cache=True, fastmath=True)
def wachse(n,al,be,ga,schritte,rmax):
    """Reiter 2005: s >= 1 ist Eis; Wasserdampf wandert auf dem Sechseckgitter (schiefe Koordinaten)"""
    s=np.full((n,n),be); c=n//2; s[c,c]=1.0; D=((1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1)); zeit=np.zeros((n,n)); u=np.empty((n,n)); v=np.empty((n,n)); R=0
    for t in range(schritte):
        for i in range(1,n-1):
            for j in range(1,n-1):
                r=s[i,j]>=1.0
                if not r:
                    for d in D:
                        if s[i+d[0],j+d[1]]>=1.0: r=True; break
                if r: v[i,j]=s[i,j]+ga; u[i,j]=0.0
                else: v[i,j]=0.0; u[i,j]=s[i,j]
        for i in range(1,n-1):
            for j in range(1,n-1):
                m=0.0
                for d in D:
                    a=i+d[0]; b=j+d[1]; m+=u[a,b] if (0<a<n-1 and 0<b<n-1) else be
                w=u[i,j]+al/2*(m/6-u[i,j]); x=w+v[i,j]
                if x>=1.0 and s[i,j]<1.0:
                    zeit[i,j]=t+1; q=max(abs(i-c),abs(j-c)); R=max(R,q)
                s[i,j]=x
        for i in range(n): s[0,i]=be; s[n-1,i]=be; s[i,0]=be; s[i,n-1]=be
        if R>=rmax: break
    return s,zeit,t+1
def kristall(al,be,ga,N=256,n=401):
    s,z,t=wachse(n,al,be,ga,9000,int(n*0.40)); eis=(s>=1.0).astype(np.float32); c=n//2; r=np.max(np.abs(np.argwhere(eis>0)-c)); y,x=np.mgrid[1:-1:N*2j,-1:1:N*2j]*r*1.08
    j=x+y/np.sqrt(3); i=-y*2/np.sqrt(3)   # Sechseck -> rechtwinklig
    f=lambda A,o=1: map_coordinates(A,[c+i,c+j],order=o,mode='constant'); d=np.where(eis>0,np.clip(s-1.0,0,2.0),0); a=np.clip(gaussian_filter(f(eis),0.8)*1.6-0.3,0,1); h=gaussian_filter(f(d/ (np.percentile(d[eis>0],97)+1e-6)),0.7); gx,gy=np.gradient(gaussian_filter(h+a*0.8,0.9)); kante=np.clip((gx*-0.7+gy*0.7)*2.2+0.45,0,1); ring=0.5+0.5*np.sin(f(z)/t*46)
    I=np.stack([a,np.clip(0.35+0.40*np.clip(h,0,1)+0.25*ring*a,0,1),kante*a+0.45*(1-a)],-1); return I.reshape(N,2,N,2,3).mean((1,3))
def kristalle(N=256):
    r=np.random.default_rng(3); P=[(1.0,0.40,0.001),(1.0,0.30,0.004),(2.44,0.35,0.001),(1.0,0.95,0.0001),(1.9,0.50,0.0035),(2.0,0.65,0.002),(1.2,0.45,0.006),(2.6,0.40,0.0006),(1.0,0.60,0.0015),(1.5,0.35,0.0085),(2.2,0.55,0.0009),(1.6,0.38,0.0022),(1.7,0.70,0.0006),(2.45,0.45,0.003),(1.3,0.55,0.0004),(2.0,0.42,0.0016)]
    from concurrent.futures import ThreadPoolExecutor
    wachse(21,1.0,0.4,0.001,3,8); wachse_=lambda p: kristall(*p,N)
    B=[wachse_(p) for p in P]; return np.vstack([np.hstack(B[i:i+4]) for i in range(0,16,4)])
@njit(cache=True, parallel=True, fastmath=True)
def schwaden(n):
    """[Ballen, Schlieren-Grundstoff, Fein], kachelbar"""
    A=np.empty((n,n,3),np.float32); U=np.empty((n,n),np.float32); V=np.empty((n,n),np.float32)
    for j in prange(n):
        for i in range(n):
            x=i/n; y=j/n; a=0.0; b=0.0; w=0.5; p=3
            for o in range(3): a+=w*perlin(x*p,y*p,0.5,p,o+3); b+=w*perlin(x*p,y*p,0.5,p,o+13); w*=0.5; p*=2
            u=x+a*0.13; v=y+b*0.13; q=0.0; g=0.0; w=1.0; p=4
            for o in range(6): q+=w*(perlin(u*p,v*p,0.5,p,o+31)*0.5+0.5)*(0.6)+w*(1-worley(u*p,v*p,0.5,p,o+41))*0.4; g+=w; w*=0.52; p*=2
            A[j,i,0]=q/g; q=0.0; g=0.0; w=1.0; p=10
            for o in range(5): q+=w*perlin(u*p,v*p,0.5,p,o+61); g+=w; w*=0.55; p*=2
            A[j,i,1]=0.5+0.5*q/g; q=0.0; g=0.0; w=1.0; p=20
            for o in range(4): q+=w*(1-worley(x*p,y*p,0.5,p,o+81)); g+=w; w*=0.5; p*=2
            A[j,i,2]=q/g; e=a*4.2; f=b*4.2; U[j,i]=np.cos(e+f*0.4); V[j,i]=np.sin(e+f*0.4)
    return A,U,V
def dunst(n=1024):
    A,U,V=schwaden(n); s=wisch(A[...,1].copy(),U,V,int(90*n/1024),1.3,0.6); s2=wisch(A[...,1].copy(),U,V,int(30*n/1024),1.2,0.6); return np.stack([str_(A[...,0],1,99.5),np.clip(str_(s,3,99.6)*0.7+str_(s2,3,99.6)*0.3,0,1),str_(A[...,2],1,99.7)],-1)
if __name__=='__main__':
    t=time.time(); w=sys.argv[1]; n=int(sys.argv[2]); I=dict(kristalle=kristalle,dunst=dunst)[w](n); np.save(Z+w+'.npy',I.astype(np.float16)); Image.fromarray((np.clip(I,0,1)*255).astype(np.uint8)).save(Z+w+'.jpg',quality=92); print(w,I.shape,round(time.time()-t,1))
