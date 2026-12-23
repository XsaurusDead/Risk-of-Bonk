"""zirrus.py – hohe Eiswolken, kachelbar: [Federn (Cirrus), Schleier in Rippen, Häkchen (Pferdeschweife)]: Rauschen, das entlang einer Strömung verwischt wird"""
import numpy as np, sys, time
from numba import njit, prange
from rauschen import perlin, worley
from wolken import Z
@njit(cache=True, fastmath=True, inline='always')
def fb(x,y,p,o,s):
    a=1.0; t=0.0; g=0.0; q=p
    for i in range(o): t+=a*perlin(x*q,y*q,0.5,q,s+i); g+=a; a*=0.55; q*=2
    return t/g
@njit(cache=True, parallel=True, fastmath=True)
def feld(n,s):
    """Samen: feine Flocken, dazu Strömungsrichtung"""
    A=np.zeros((n,n),np.float32); U=np.zeros((n,n),np.float32); V=np.zeros((n,n),np.float32)
    for j in prange(n):
        for i in range(n):
            x=i/n; y=j/n; e=1.0/n
            A[j,i]=0.5+0.5*fb(x,y,24,5,s); a=fb(x,y,2,3,s+20)*1.5+fb(x,y,6,2,s+30)*0.5; U[j,i]=np.cos(a); V[j,i]=np.sin(a)
    return A,U,V
@njit(cache=True, parallel=True, fastmath=True)
def wisch(A,U,V,L,schritt,zieh):
    """entlang der Strömung mitteln (Linienfaltung), hinten dünner"""
    n=A.shape[0]; O=np.empty((n,n),np.float32)
    for j in prange(n):
        for i in range(n):
            x=float(i); y=float(j); t=0.0; g=0.0
            for k in range(L):
                X=int(x)%n; Y=int(y)%n; w=np.exp(-zieh*k/L); t+=A[Y,X]*w; g+=w; x+=U[Y,X]*schritt; y+=V[Y,X]*schritt
            O[j,i]=t/g
    return O
@njit(cache=True, parallel=True, fastmath=True)
def maske(n,s,p):
    M=np.empty((n,n),np.float32)
    for j in prange(n):
        for i in range(n): M[j,i]=0.5+0.5*fb(i/n,j/n,p,4,s)
    return M
def str_(a,lo,hi): p,q=np.percentile(a[::4,::4],[lo,hi]); t=np.clip((a-p)/(q-p),0,1); return t
def zirrus(n=2048):
    k=n/2048; A,U,V=feld(n,3); G=maske(n,61,3); G2=maske(n,71,2); G3=maske(n,81,4)
    a=str_(wisch(A,U,V,int(150*k),1.6,2.0),20,99.6); b=str_(wisch(A**2,U,V,int(50*k),1.4,1.0),35,99.7); fed=(0.62*a**1.6+0.38*b**2.0)*np.clip((str_(G,2,98)-0.34)*2.2,0,1)
    A2,U2,V2=feld(n,113); x=np.arange(n)/n; X,Y=np.meshgrid(x,x); rip=0.5+0.5*np.sin(2*np.pi*(X*26+Y*17)+(maske(n,91,4)-0.5)*22+(maske(n,95,9)-0.5)*7); sch=(0.35+0.65*rip*str_(maske(n,99,12),5,95))*str_(wisch(A2,U2,V2,int(60*k),1.4,0.8),5,99)*np.clip((str_(G2,2,98)-0.30)*2.0,0,1)
    A3,U3,V3=feld(n,213); U3=U3*0.5+0.86; q=np.hypot(U3,V3); U3/=q; V3/=q; sam=np.clip(str_(maske(n,221,22),50,99.8)*1.2-0.35,0,1)**1.5; hak=str_(wisch(sam.astype(np.float32),U3.astype(np.float32),V3.astype(np.float32),int(230*k),1.5,2.6),30,99.8)**0.9*(0.45+0.55*str_(wisch(A3,U3,V3,int(90*k),1.4,0.5),10,99))*np.clip((str_(G3,2,98)-0.25)*2,0,1)
    return np.clip(np.stack([fed,sch,hak],-1),0,1).astype(np.float32)
if __name__=='__main__':
    from PIL import Image
    t=time.time(); n=int(sys.argv[1]); C=zirrus(n); np.save(Z+'zirrus_%d.npy'%n,C.astype(np.float16)); print(round(time.time()-t,1)); h=np.array((0.30,0.55,0.88)); Image.fromarray((np.hstack([h*(1-C[...,i:i+1]*0.9)+C[...,i:i+1]*0.9 for i in range(3)])*255).astype(np.uint8)).save(Z+'zirrus.jpg',quality=90)
