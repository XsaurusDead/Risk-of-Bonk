"""gestirne.py – Mond, Planeten, Ringe, Galaxien, Nebel, Milchstraße, Schwarzes Loch, Korona"""
import numpy as np, sys, time
from numba import njit, prange
from scipy.ndimage import gaussian_filter, map_coordinates
from rauschen import perlin, worley
from wolken import Z
from PIL import Image
@njit(cache=True, fastmath=True, inline='always')
def fb3(x,y,z,o,s,g=0.5,l=2.02):
    a=1.0; t=0.0; n=0.0
    for i in range(o): t+=a*perlin(x+50,y+50,z+50,1000003,s+i); n+=a; a*=g; x*=l; y*=l; z*=l
    return t/n
@njit(cache=True, fastmath=True, inline='always')
def grat(x,y,z,o,s):
    a=1.0; t=0.0; n=0.0
    for i in range(o): v=1.0-abs(perlin(x+50,y+50,z+50,1000003,s+i))*1.9; t+=a*v*v; n+=a; a*=0.5; x*=2.03; y*=2.03; z*=2.03
    return t/n
def kugelnetz(W,H):
    lo=(np.arange(W)+0.5)/W*2*np.pi; la=(0.5-(np.arange(H)+0.5)/H)*np.pi; L,B=np.meshgrid(lo,la); return np.cos(B)*np.cos(L),np.sin(B),np.cos(B)*np.sin(L)   # x,y,z – passt zu SphereGeometry bis auf Drehung
@njit(cache=True, parallel=True, fastmath=True)
def krater(Hh,A,X,Y,Zz,K,strahl):
    """K: cx,cy,cz (Einheitsvektor), Radius (Winkel), Tiefe, Frische"""
    H,W=X.shape
    for j in prange(H):
        for i in range(W):
            x=X[j,i]; y=Y[j,i]; z=Zz[j,i]; h=0.0; a=0.0
            for k in range(K.shape[0]):
                R=K[k,3]; c=x*K[k,0]+y*K[k,1]+z*K[k,2]
                lim=R*(9.0 if K[k,5]>0.5 else 2.2)
                if c<np.cos(min(lim,3.1)): continue
                d=np.sqrt(max(0.0,2-2*c))/R; t=K[k,4]
                if d<2.2:
                    wob=1.0+0.10*perlin(x*3/R*0.2+9,y*3/R*0.2+9,z*3/R*0.2+9,100003,k&255); e=d*wob
                    if e<1.0: h+=t*(-1.0+1.35*max(0.0,(e*e-0.25)/0.75)**1.6 if e>0.5 else -1.0); 
                    if K[k,3]>0.05 and e<0.18: h+=t*0.55*(1-e/0.18)          # Zentralberg
                    w=(e-1.0)/0.16; h+=t*0.45*np.exp(-w*w) + (t*0.30*np.exp(-(e-1.0)*2.4) if e>1.0 else 0.0)
                if K[k,5]>0.5 and d>0.9:                                      # frische Krater werfen helle Strahlen
                    ux=x-c*K[k,0]; uy=y-c*K[k,1]; uz=z-c*K[k,2]; n=np.sqrt(ux*ux+uy*uy+uz*uz)+1e-9; ux/=n; uy/=n; uz/=n
                    s=perlin(ux*7+60,uy*7+60,uz*7+60,100003,int(K[k,3]*9999)); q=max(0.0,s*2.2-0.15)*np.exp(-d*0.42); a+=strahl*K[k,5]*(q+0.55*np.exp(-(d-0.9)*1.9))
                elif K[k,5]>0.5: a+=strahl*0.35
            Hh[j,i]+=h; A[j,i]+=a
@njit(cache=True, parallel=True, fastmath=True)
def feld(X,Y,Zz,f,o,s,art):
    H,W=X.shape; O=np.empty((H,W),np.float32)
    for j in prange(H):
        for i in range(W):
            x=X[j,i]*f; y=Y[j,i]*f; z=Zz[j,i]*f
            if art==0: O[j,i]=fb3(x,y,z,o,s)
            elif art==1: O[j,i]=grat(x,y,z,o,s)
            elif art==2: a=fb3(x,y,z,3,s+40)*1.1; b=fb3(x+5,y,z,3,s+50)*1.1; O[j,i]=fb3(x+a,y+b,z-a,o,s)
            else: O[j,i]=worley(x+50,y+50,z+50,1000003,s)
    return O
def kraterliste(rng,n,rmin,rmax,hoch,frisch,exp=2.0):
    v=rng.normal(size=(n,3)); v/=np.linalg.norm(v,axis=1)[:,None]; u=rng.uniform(size=n); r=(rmin**-exp+u*(rmax**-exp-rmin**-exp))**(-1/exp); r=np.sort(r)[::-1]; return np.column_stack([v,r,hoch*r**0.75,(rng.uniform(size=n)<frisch)*rng.uniform(0.6,1,n)])
def neig(H,X,staerke):
    """Neigung in Länge/Breite (für die Beleuchtung), 0.5 = flach"""
    h,w=H.shape; cosb=np.maximum(0.15,np.cos((0.5-(np.arange(h)+0.5)/h)*np.pi))[:,None]; gx=(np.roll(H,-1,1)-np.roll(H,1,1))*w/(4*np.pi)/cosb; gy=np.gradient(H,axis=0)*h/np.pi; return np.clip(0.5-gx*staerke,0,1),np.clip(0.5+gy*staerke,0,1)
def mond(W=2048):
    """[Helligkeit, Neigung x, Neigung y]; vordere Seite bei Länge 90° (Blickrichtung +z)"""
    Hn=W//2; X,Y,Q=kugelnetz(W,Hn); r=np.random.default_rng(12); H=np.zeros((Hn,W),np.float32); A=np.zeros((Hn,W),np.float32)
    M=np.zeros((Hn,W),np.float32)   # Meere: große dunkle Becken
    for (x,y,z,R) in [(-0.40,0.50,0.77,0.30),(-0.62,0.22,0.75,0.24),(0.24,0.44,0.86,0.20),(0.42,0.17,0.88,0.22),(0.76,0.28,0.58,0.13),(-0.58,-0.05,0.80,0.22),(-0.26,-0.32,0.91,0.20),(-0.56,-0.38,0.74,0.13),(0.62,-0.08,0.78,0.17),(0.46,-0.24,0.85,0.11),(0.05,0.68,0.73,0.11),(-0.14,0.18,0.97,0.10)]:
        n=np.sqrt(x*x+y*y+z*z); d=np.arccos(np.clip((X*x+Y*y+Q*z)/n,-1,1))/R; M=np.maximum(M,np.clip((1.75-d)/1.2,0,1))
    M=np.clip((M-0.52+feld(X,Y,Q,3.6,7,5,2)*0.95)*2.6+0.15,0,1); M=M*M*(3-2*M)
    krater(H,A,X,Y,Q,kraterliste(r,26,0.06,0.17,0.060,0.0),0.30); k=kraterliste(r,1500,0.007,0.06,0.060,0.004); krater(H,A,X,Y,Q,k,0.30)
    krater(H,A,X,Y,Q,np.array([[-0.02,-0.68,0.73,0.050,0.010,1.0],[-0.34,0.17,0.92,0.038,0.008,0.8],[-0.60,0.13,0.79,0.026,0.006,0.7],[0.62,-0.45,0.64,0.03,0.006,0.6]])/np.array([1,1,1,1,1,1]),0.34)
    H*=1-0.75*M; H+=feld(X,Y,Q,9,7,9,1)*0.0050*(1-0.7*M)+feld(X,Y,Q,40,4,19,0)*0.0010; al=0.80-0.36*M+feld(X,Y,Q,6,7,29,0)*0.16+feld(X,Y,Q,30,4,33,0)*0.08+A*0.9; al=np.clip(al,0.12,1); nx,ny=neig(H,X,0.9); return np.stack([al,nx,ny],-1)
def farbe(t,stufen):
    p=np.array([s[0] for s in stufen]); c=np.array([s[1] for s in stufen],np.float32)/255; return np.stack([np.interp(t,p,c[:,i]) for i in range(3)],-1).astype(np.float32)
@njit(cache=True, parallel=True, fastmath=True)
def wirbel(X,Y,Q,sts,staerke,s):
    """Strömung eines Gasriesen: gegenläufige Bänder, Wirbel an den Grenzen; verfolgt jeden Punkt zurück und liefert die Herkunftsbreite und feine Schlieren"""
    H,W=X.shape; O=np.empty((H,W,2),np.float32)
    for j in prange(H):
        for i in range(W):
            x=X[j,i]; y=Y[j,i]; z=Q[j,i]
            for k in range(20):
                e=0.012; f=3.2
                def_n=perlin(x*f+50,y*f*2.6+50,z*f+50,1000003,s)
                a1=perlin(x*7+50,(y+e)*13+50,z*7+50,1000003,s+3)-perlin(x*7+50,(y-e)*13+50,z*7+50,1000003,s+3); lon=np.arctan2(z,x); a2=0.0
                b1=perlin((x*np.cos(e)-z*np.sin(e))*7+50,y*13+50,(z*np.cos(e)+x*np.sin(e))*7+50,1000003,s+3)-perlin((x*np.cos(e)+z*np.sin(e))*7+50,y*13+50,(z*np.cos(e)-x*np.sin(e))*7+50,1000003,s+3)
                dl=np.sin(y*21.0)*0.012+a1*0.13*staerke+def_n*0.006; dy=-b1*0.085*staerke
                for q in range(sts.shape[0]):   # ovale Stürme
                    dq=np.arctan2(np.sin(lon-sts[q,0]),np.cos(lon-sts[q,0])); u=dq/sts[q,2]; v=(y-sts[q,1])/(sts[q,2]*0.5); d=u*u+v*v
                    if d<4: g=np.exp(-d*1.1)*sts[q,3]; dl+=-v*g*sts[q,2]*0.5; dy+=u*g*sts[q,2]*0.25
                lon+=dl; y=min(0.999,max(-0.999,y+dy)); r=np.sqrt(1-y*y); x=np.cos(lon)*r; z=np.sin(lon)*r
            O[j,i,0]=y; O[j,i,1]=fb3(x*4,y*24,z*4,4,s+7)
    return O
def gasriese(W,sts,stufen,staerke,s,baender=9.0):
    X,Y,Q=kugelnetz(W,W//2); O=wirbel(X,Y,Q,np.array(sts,np.float64),staerke,s); y=O[...,0]; n=O[...,1]
    b=np.interp(y,np.linspace(-1,1,400),0.5+0.5*gaussian_filter(np.random.default_rng(s).normal(size=400),400/baender/6)/0.12*0.45); t=np.clip(b*0.85+n*0.42+0.07,0,1); C=farbe(t,stufen); lon=np.arctan2(Q,X)
    for q in sts:
        if len(q)>4 and q[4] is not None: 
            pass
    for (L,yb,R,g) in sts:
        u=np.arctan2(np.sin(lon-L),np.cos(lon-L))/R; v=(Y-yb)/(R*0.5); d=np.sqrt(u*u+v*v)+n*0.25; w=np.clip((1.0-d)*3,0,1)[...,None]; ring=np.exp(-((d-1.0)/0.16)**2)[...,None]; C=C*(1-0.70*w)+0.70*w*farbe(np.clip(1-d+0.2*n,0,1),STURM if g>0 else STURM2); C=C+(1-C)*ring*0.30
    pol=np.clip((np.abs(Y)-0.80)*4,0,1)[...,None]; return np.clip(C*(1-0.30*pol)*(0.94+0.10*n[...,None]),0,1)
STURM=[(0,(176,74,40)),(0.5,(214,110,66)),(1,(150,50,30))]; STURM2=[(0,(240,236,224)),(1,(255,255,250))]
def gestein(W):
    """Rostplanet mit Schluchten, Kratern, Eiskappen und Staub"""
    X,Y,Q=kugelnetz(W,W//2); r=np.random.default_rng(5); K=feld(X,Y,Q,1.6,7,3,2); G=feld(X,Y,Q,2.4,7,13,1); H=K*0.10+G*0.03; A=np.zeros_like(H); krater(H,A,X,Y,Q,kraterliste(r,500,0.010,0.11,0.05,0.0),0)
    sl=np.exp(-((Y-0.08*np.sin(np.arctan2(Q,X)*3)+K*0.12)/0.030)**2)*np.clip(np.cos(np.arctan2(Q,X)-1.6)*2-0.6,0,1); H-=sl*0.07; t=np.clip(0.52+K*1.25+feld(X,Y,Q,11,6,31,0)*0.35-sl*0.4,0,1)
    C=farbe(t,[(0,(66,30,26)),(0.3,(122,54,34)),(0.55,(182,92,50)),(0.8,(220,142,84)),(1,(244,196,140))]); nx,ny=neig(H,X,0.55); lo=0.62+0.38*np.clip(0.5+(nx-0.5)*-1.4+(ny-0.5)*1.4,0,1)*1.35; C*=lo[...,None]
    kap=np.clip((np.abs(Y)-0.935+feld(X,Y,Q,5,6,41,0)*0.12)*18,0,1)[...,None]; return np.clip(C*(1-kap)+np.array((0.95,0.97,1.0))*(0.86+0.14*G[...,None])*kap,0,1)
def ozean(W):
    """Meereswelt: Inseln, Eis an den Polen, Wolkenwirbel"""
    X,Y,Q=kugelnetz(W,W//2); K=feld(X,Y,Q,1.7,8,7,2)+feld(X,Y,Q,4,6,17,1)*0.10-0.05; land=np.clip((K-0.07)*22,0,1); t=np.clip((K-0.05)*2.4,0,1); see=farbe(np.clip((K+0.55)*1.25,0,1),[(0,(6,22,70)),(0.5,(12,62,132)),(0.85,(30,132,176)),(1,(110,214,214))]); L=farbe(t,[(0,(208,190,136)),(0.12,(86,140,70)),(0.4,(48,104,58)),(0.65,(120,104,78)),(1,(236,240,246))]); C=see*(1-land[...,None])+L*land[...,None]
    e=np.clip((np.abs(Y)-0.90+feld(X,Y,Q,4,6,27,0)*0.20)*12,0,1)[...,None]; C=C*(1-e)+np.array((0.90,0.95,1.0))*e; O=wirbel(X,Y,Q,np.array([[1.0,0.35,0.30,1.6],[3.6,-0.30,0.34,-1.6],[5.0,0.55,0.22,1.5]]),1.05,61); w=np.clip((O[...,1]*1.5+feld(X,Y,Q,2.6,6,77,2)*1.2+0.02)*2.0,0,1)[...,None]**1.2
    return np.clip(C*(1-w*0.92)+np.array((0.98,0.99,1.0))*w*0.92,0,1)
def lava(W):
    """Glutwelt: schwarze Schollen; Glut steht im Alphaersatz (rot kräftig) – [r,g,b], das Leuchten ergibt sich aus der Farbe"""
    X,Y,Q=kugelnetz(W,W//2); g=feld(X,Y,Q,3.1,7,3,1); g2=feld(X,Y,Q,8,5,13,1); K=feld(X,Y,Q,2.0,6,23,2); r=np.clip((g-0.58)*3.2,0,1)*np.clip(K*3+0.75,0,1)+np.clip((g2-0.66)*3,0,1)*0.55*np.clip(K*3+0.4,0,1); C=farbe(np.clip(0.4+K*1.1+g2*0.12,0,1),[(0,(18,12,18)),(0.5,(48,34,40)),(1,(98,74,72))]); G=farbe(np.clip(r,0,1),[(0,(0,0,0)),(0.3,(150,24,6)),(0.65,(255,104,18)),(1,(255,226,130))]); return np.clip(C*(1-np.clip(r,0,1)[...,None]*0.8)+G,0,1)
def ringe(W=2048):
    """Ringprofil: 1 Zeile innen->außen [Farbe rgb], darunter Dichte"""
    r=np.random.default_rng(9); x=np.linspace(0,1,W); d=np.zeros(W)
    for (a,b,h) in [(0.02,0.16,0.35),(0.17,0.50,0.95),(0.56,0.83,0.80),(0.86,0.875,0.55),(0.93,0.985,0.22)]: d=np.maximum(d,h*np.clip((x-a)*90,0,1)*np.clip((b-x)*90,0,1))
    f=gaussian_filter(r.normal(size=W),1.2)*1.4+gaussian_filter(r.normal(size=W),6)*4+gaussian_filter(r.normal(size=W),30)*8; d*=np.clip(0.72+0.20*f,0.05,1); 
    for q in (0.30,0.405,0.69,0.765): d*=1-0.85*np.exp(-((x-q)/0.0035)**2)
    C=farbe(np.clip(0.5+gaussian_filter(r.normal(size=W),14)*5,0,1),[(0,(150,118,92)),(0.5,(214,186,148)),(1,(246,232,208))]); return np.vstack([np.repeat(C[None],4,0),np.repeat(np.repeat(d[None,:,None],3,2),4,0)])
if __name__=='__main__':
    Wz=int(sys.argv[2]) if len(sys.argv)>2 else 1024; W=2*Wz; t=time.time()
    AL=dict(mond=lambda:mond(W),gas1=lambda:gasriese(W,[(1.2,-0.36,0.30,1.7),(3.4,0.22,0.13,-1.2),(4.6,-0.58,0.12,-1.2),(5.4,0.44,0.10,1.2)],[(0,(116,66,44)),(0.25,(176,112,72)),(0.5,(224,176,126)),(0.75,(246,220,180)),(1,(255,244,224))],1.0,5),
      gas2=lambda:gasriese(W,[(0.8,0.30,0.24,-1.6),(3.0,-0.24,0.16,1.4),(4.9,0.05,0.12,-1.2)],[(0,(46,28,92)),(0.3,(92,58,158)),(0.55,(150,104,206)),(0.8,(206,170,238)),(1,(250,226,255))],1.25,15,7.0),
      gestein=lambda:gestein(W),ozean=lambda:ozean(W),lava=lambda:lava(W),ringe=lambda:ringe(2048))
    for n in (AL if sys.argv[1]=='alle' else sys.argv[1].split(',')):
        t=time.time(); I=AL[n](); I=I if n=='ringe' else I.reshape(I.shape[0]//2,2,I.shape[1]//2,2,3).mean((1,3)); np.save(Z+'g_'+n+'.npy',I.astype(np.float16)); Image.fromarray((np.clip(I,0,1)*255).astype(np.uint8)).save(Z+'g_'+n+'.jpg',quality=92); print(n,I.shape,round(time.time()-t,1),flush=True)
