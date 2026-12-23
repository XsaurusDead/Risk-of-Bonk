"""rauschen.py – kachelbares Rauschen (Perlin, Worley) in 2D/3D und Abtaster, alles in numba"""
import numpy as np, numba as nb
from numba import njit, prange
@njit(cache=True, inline='always')
def h3(x,y,z,s):
    n=(x*374761393+y*668265263+z*2147483647+s*1274126177)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff; n=((n^(n>>16))*2246822519)&0xffffffff; return (n^(n>>13))&0xffffffff
@njit(cache=True, inline='always')
def grad(h,x,y,z):
    h&=15; u=x if h<8 else y; v=y if h<4 else (x if h==12 or h==14 else z); return (u if h&1==0 else -u)+(v if h&2==0 else -v)
@njit(cache=True, fastmath=True)
def perlin(x,y,z,p,s):
    """periodisch mit p Zellen; Ergebnis etwa -1..1"""
    X=int(np.floor(x)); Y=int(np.floor(y)); Z=int(np.floor(z)); x-=X; y-=Y; z-=Z
    u=x*x*x*(x*(x*6-15)+10); v=y*y*y*(y*(y*6-15)+10); w=z*z*z*(z*(z*6-15)+10)
    X0=X%p; X1=(X+1)%p; Y0=Y%p; Y1=(Y+1)%p; Z0=Z%p; Z1=(Z+1)%p
    a=grad(h3(X0,Y0,Z0,s),x,y,z); b=grad(h3(X1,Y0,Z0,s),x-1,y,z); c=grad(h3(X0,Y1,Z0,s),x,y-1,z); d=grad(h3(X1,Y1,Z0,s),x-1,y-1,z)
    e=grad(h3(X0,Y0,Z1,s),x,y,z-1); f=grad(h3(X1,Y0,Z1,s),x-1,y,z-1); g=grad(h3(X0,Y1,Z1,s),x,y-1,z-1); i=grad(h3(X1,Y1,Z1,s),x-1,y-1,z-1)
    a+=u*(b-a); c+=u*(d-c); e+=u*(f-e); g+=u*(i-g); a+=v*(c-a); e+=v*(g-e); return a+w*(e-a)
@njit(cache=True, fastmath=True)
def worley(x,y,z,p,s):
    """Abstand zum nächsten Punkt, 0..~1, periodisch"""
    X=int(np.floor(x)); Y=int(np.floor(y)); Z=int(np.floor(z)); m=9.0
    for i in range(-1,2):
        for j in range(-1,2):
            for k in range(-1,2):
                h=h3((X+i)%p,(Y+j)%p,(Z+k)%p,s); dx=X+i+((h&1023)/1023.0)-x; dy=Y+j+(((h>>10)&1023)/1023.0)-y; dz=Z+k+(((h>>20)&1023)/1023.0)-z
                d=dx*dx+dy*dy+dz*dz
                if d<m: m=d
    return min(1.0,np.sqrt(m))
@njit(cache=True, parallel=True, fastmath=True)
def _volumen(n,p,okt,art,s):
    V=np.empty((n,n,n),np.float32)
    for i in prange(n):
        for j in range(n):
            for k in range(n):
                a=1.0; t=0.0; g=0.0; q=p
                for o in range(okt):
                    x=i/n*q; y=j/n*q; z=k/n*q
                    v=(1.0-worley(x,y,z,q,s+o)) if art==1 else 0.5+0.5*perlin(x,y,z,q,s+o)
                    t+=v*a; g+=a; a*=0.5; q*=2
                V[i,j,k]=t/g
    return V
def volumen(n,p,okt,art,s):
    """art 1 = Blumenkohl (umgekehrtes Worley), 0 = Perlin; auf 0..1 gestreckt"""
    V=_volumen(n,p,okt,art,s); lo,hi=np.percentile(V[::4,::4,::4],[0.3,99.7]); return np.clip((V-lo)/(hi-lo),0,1).astype(np.float32)
@njit(cache=True, inline='always', fastmath=True)
def tri(V,x,y,z):
    """x,y,z in Kacheln (1 = einmal rundum)"""
    n=V.shape[0]; x=(x-np.floor(x))*n; y=(y-np.floor(y))*n; z=(z-np.floor(z))*n
    X=int(x); Y=int(y); Z=int(z); x-=X; y-=Y; z-=Z; X%=n; Y%=n; Z%=n; X1=X+1 if X+1<n else 0; Y1=Y+1 if Y+1<n else 0; Z1=Z+1 if Z+1<n else 0
    a=V[X,Y,Z]*(1-z)+V[X,Y,Z1]*z; b=V[X,Y1,Z]*(1-z)+V[X,Y1,Z1]*z; c=V[X1,Y,Z]*(1-z)+V[X1,Y,Z1]*z; d=V[X1,Y1,Z]*(1-z)+V[X1,Y1,Z1]*z
    a+=(b-a)*y; c+=(d-c)*y; return a+(c-a)*x
