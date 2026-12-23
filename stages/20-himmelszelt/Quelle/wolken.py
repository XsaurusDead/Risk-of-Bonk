"""wolken.py – Haufenwolken als Volumen: Blumenkohl aus Kugeln auf Kugeln, Rauschen, Licht aus sechs Richtungen.
Achsen des Gitters = Achsen der Karte: x rechts, y oben, z zum Betrachter. Ergebnis je Wolke: [rechts, links, oben], [vorn, hinten, Deckung]"""
import numpy as np, sys, time
from numba import njit, prange
from rauschen import volumen, tri
import os
D=os.path.dirname(os.path.abspath(__file__)); Z=D+'/probe/'
def vol():
    f=Z+'vol.npz'
    if not os.path.exists(f): np.savez(f,b=volumen(128,4,3,1,11),d=volumen(96,6,3,1,23),p=volumen(96,4,4,0,37))
    q=np.load(f); return q['b'],q['d'],q['p']
@njit(cache=True, fastmath=True)
def kugeln(F,C,x0,y0,z0,h):
    """F = kleinster Abstand (negativ innen) zu allen Kugeln, nur im Umkreis jeder Kugel gerechnet"""
    ny,nx,nz=F.shape
    for c in range(C.shape[0]):
        cx,cy,cz,R=C[c]; B=R*1.35
        for j in range(max(0,int((cy-B-y0)/h)),min(ny,int((cy+B-y0)/h)+2)):
            dy=y0+j*h-cy
            for i in range(max(0,int((cx-B-x0)/h)),min(nx,int((cx+B-x0)/h)+2)):
                dx=x0+i*h-cx; q=dx*dx+dy*dy
                if q>B*B: continue
                for k in range(max(0,int((cz-B-z0)/h)),min(nz,int((cz+B-z0)/h)+2)):
                    dz=z0+k*h-cz; d=np.sqrt(q+dz*dz)-R
                    if d<F[j,i,k]: F[j,i,k]=d
@njit(cache=True, parallel=True, fastmath=True)
def dichte(F,VB,VD,VP,x0,y0,z0,h,sx,sy,sz,basis,kipp,A1,A2,A3,weich,fz,ambossY):
    ny,nx,nz=F.shape; ck=np.cos(kipp); sk=np.sin(kipp)
    for j in prange(ny):
        for i in range(nx):
            for k in range(nz):
                d=F[j,i,k]
                if d>0.09: F[j,i,k]=0.0; continue
                x=x0+i*h; y=y0+j*h; z=z0+k*h
                wy=y*ck+z*sk; u=(wy-basis); auf=min(1.0,max(0.0,u/0.12))   # Höhe über der Wolkenbasis (Karte ist leicht gekippt: wir schauen von unten)
                px=x*fz+sx; py=y*fz*1.05+sy; pz=z*fz+sz
                w=tri(VP,px*0.45,py*0.45,pz*0.45)-0.5; px+=w*0.10; py+=w*0.08
                b=tri(VB,px,py,pz); e=tri(VD,px*2.7,py*2.7,pz*2.7); f=tri(VD,px*7.3,py*7.3,pz*7.3); g=tri(VP,px*3.1,py*3.1,pz*3.1)
                n=(b-0.55)*A1*(0.35+0.65*auf)+(e-0.5)*A2+(f-0.5)*A3
                d2=d-n+(1.0-auf)*(0.012+0.05*(g-0.35))
                v=-d2/weich
                if v<=0.0: F[j,i,k]=0.0; continue
                v=min(1.0,v); v*=min(1.0,max(0.0,u/0.05+0.35+(g-0.5)*1.4)) if u<0.05 else 1.0
                F[j,i,k]=max(0.0,v)
@njit(cache=True, parallel=True, fastmath=True)
def halb(D):
    ny,nx,nz=D.shape; my,mx,mz=(ny+1)//2,(nx+1)//2,(nz+1)//2; E=np.zeros((my,mx,mz),np.float32)
    for j in prange(my):
        for i in range(mx):
            for k in range(mz):
                a=0.0; n=0
                for p in range(2):
                    for q in range(2):
                        for r in range(2):
                            y=2*j+p; x=2*i+q; z=2*k+r
                            if y<ny and x<nx and z<nz: a+=D[y,x,z]; n+=1
                E[j,i,k]=a/n
    return E
@njit(cache=True, parallel=True, fastmath=True)
def tiefen(D,s):
    """optische Tiefe zum Licht: rechts, links, oben, vorn, hinten, unten"""
    ny,nx,nz=D.shape; T=np.zeros((ny,nx,nz,6),np.float32)
    for j in prange(ny):
        for k in range(nz):
            a=0.0
            for i in range(nx-1,-1,-1): T[j,i,k,0]=a+D[j,i,k]*s*0.5; a+=D[j,i,k]*s
            a=0.0
            for i in range(nx): T[j,i,k,1]=a+D[j,i,k]*s*0.5; a+=D[j,i,k]*s
        for i in range(nx):
            a=0.0
            for k in range(nz-1,-1,-1): T[j,i,k,3]=a+D[j,i,k]*s*0.5; a+=D[j,i,k]*s
            a=0.0
            for k in range(nz): T[j,i,k,4]=a+D[j,i,k]*s*0.5; a+=D[j,i,k]*s
    for i in prange(nx):
        for k in range(nz):
            a=0.0
            for j in range(ny-1,-1,-1): T[j,i,k,2]=a+D[j,i,k]*s*0.5; a+=D[j,i,k]*s
            a=0.0
            for j in range(ny): T[j,i,k,5]=a+D[j,i,k]*s*0.5; a+=D[j,i,k]*s
    return T
@njit(cache=True, parallel=True, fastmath=True)
def sammeln(D,T,s):
    ny,nx,nz=D.shape; my,mx,mz=T.shape[:3]; A=np.zeros((ny,nx,7),np.float32)
    for j in prange(ny):
        L=np.zeros(6); gy=min(max(j*0.5-0.25,0.0),my-1.001); J=int(gy); gy-=J
        for i in range(nx):
            gx=min(max(i*0.5-0.25,0.0),mx-1.001); I=int(gx); gx-=I; t=1.0
            for q in range(6): L[q]=0.0
            for k in range(nz-1,-1,-1):
                d=D[j,i,k]
                if d<=0.0: continue
                K=min(k>>1,mz-1); a=1.0-np.exp(-d*s); w=t*a
                for q in range(6):
                    o=(T[J,I,K,q]*(1-gx)+T[J,I+1,K,q]*gx)*(1-gy)+(T[J+1,I,K,q]*(1-gx)+T[J+1,I+1,K,q]*gx)*gy
                    L[q]+=w*(0.52*np.exp(-o)+0.30*np.exp(-o*0.28)+0.18*np.exp(-o*0.07))
                t*=1.0-a
                if t<0.004: break
            al=1.0-t; A[j,i,6]=al
            for q in range(6): A[j,i,q]=L[q]/max(al,1e-4)
    return A
def licht(D,h,sig):
    """Licht aus sechs Achsrichtungen (Summe über mehrfache Streuung), von vorn nach hinten aufaddiert"""
    return sammeln(D,tiefen(halb(D),sig*h*2),sig*h)
@njit(cache=True, fastmath=True)
def linsen(F,L,x0,y0,z0,h):
    ny,nx,nz=F.shape
    for c in range(L.shape[0]):
        cx,cy,cz,rx,ry,rz=L[c]
        for j in range(ny):
            for i in range(nx):
                q=((x0+i*h-cx)/rx)**2+((y0+j*h-cy)/ry)**2
                if q>2.0: continue
                for k in range(nz):
                    d=(np.sqrt(q+((z0+k*h-cz)/rz)**2)-1.0)*ry
                    if d<F[j,i,k]: F[j,i,k]=d
def blumenkohl(rng,stamm,stufen=3,kinder=9,streu=1.0):
    """aus Grundkugeln wachsen kleinere Kugeln, vor allem nach oben und zur Seite"""
    alle=[tuple(c) for c in stamm]; vor=alle[:]
    for st in range(stufen):
        neu=[]
        for (x,y,z,R) in vor:
            for _ in range(kinder if st==0 else max(3,kinder-3*st)):
                a=rng.uniform(0,2*np.pi); e=np.arcsin(rng.uniform(-0.25,1.0)); r=R*rng.uniform(0.32,0.58); q=R*rng.uniform(0.78,1.0)*streu
                neu.append((x+np.cos(a)*np.cos(e)*q,y+np.sin(e)*q*0.95,z+np.sin(a)*np.cos(e)*q,r))
        alle+=neu; vor=neu
    return np.array([c for c in alle if c[3]>0.008],np.float64)
def wolke(bau,W=1024,H=512,q=1.0,seed=1):
    """bau: dict(stamm, basis, breite, stufen, kinder, A, sig, tiefe, kipp). Koordinaten: Karte ist 1 breit, H/W hoch, Basis unten"""
    nx=int(W*q); ny=int(H*q); B=1.0; h=B/nx; tz=bau.get('tiefe',0.46); nz=int(tz/h); kipp=bau.get('kipp',0.30); rng=np.random.default_rng(seed)
    C=blumenkohl(rng,bau['stamm'],bau.get('stufen',3),bau.get('kinder',9)) if bau['stamm'] else np.zeros((0,4)); C=C[C[:,1]>bau['basis']-0.02-C[:,3]*0.5]
    if bau.get('schirm') is not None: C=np.vstack([C,bau['schirm']])
    # Welt -> Karte: um x gekippt (Blick von schräg unten)
    c,s=np.cos(kipp),np.sin(kipp); K=C.copy(); K[:,1]=C[:,1]*c-C[:,2]*s; K[:,2]=C[:,1]*s+C[:,2]*c; 
    zm=float((K[:,2].min()+K[:,2].max())/2) if len(K) else 0.0; x0=-0.5; y0=0.0+bau.get('unten',0.0); z0=zm-tz/2; K[:,0]=C[:,0]
    F=np.full((ny,nx,nz),1.0,np.float32); kugeln(F,K,x0,y0,z0,h); linsen(F,np.array(bau['linsen'],np.float64),x0,y0,z0,h) if bau.get('linsen') else None; VB,VD,VP=vol(); A=bau.get('A',(0.085,0.036,0.013)); o=rng.uniform(0,1,3)
    dichte(F,VB,VD,VP,x0,y0,z0,h,*o,bau['basis'],kipp,*A,bau.get('weich',0.022),bau.get('fz',2.6),9.0)
    # Rand der Karte: nichts darf angeschnitten sein
    e=max(2,int(0.012*nx)); r=np.ones((ny,nx,1),np.float32); f=np.linspace(0,1,e,dtype=np.float32); r[:,:e,0]*=f; r[:,-e:,0]*=f[::-1]; r[:e]*=f[:,None,None]; r[-e:]*=f[::-1][:,None,None]; F*=r
    return licht(F,h,bau.get('sig',55.0))[::-1]
def bild(A,sonne=(0.45,0.6,0.35),lo=(0.50,0.60,0.76),hi=(1.0,0.97,0.91),him=((0.30,0.55,0.88),(0.62,0.80,0.95))):
    """Vorschau: beleuchtet vor blauem Himmel"""
    x,y,z=np.array(sonne)/np.linalg.norm(sonne); g=max(x,0)*A[...,0]+max(-x,0)*A[...,1]+max(y,0)*A[...,2]+max(z,0)*A[...,3]+max(-z,0)*A[...,4]; g=g/(abs(x)+abs(y)+abs(z)); amb=A[...,2]*0.6+A[...,5]*0.4
    k=np.clip(g*1.25+amb*0.25-0.08,0,1); k=k*k*(3-2*k); c=np.array(lo)*(1-k[...,None])+np.array(hi)*k[...,None]; H=A.shape[0]; v=np.linspace(0,1,H)[:,None,None]; s=np.array(him[0])*(1-v)+np.array(him[1])*v
    al=A[...,6:7]; return np.clip(s*(1-al)+c*al,0,1)
def stamm(rng,breite,hoehe,n,basis=0.06,tz=0.10,spitz=1.4,dick=1.0):
    """Grundkugeln eines Haufens: in der Mitte hoch, am Rand flach"""
    L=[]
    for i in range(n):
        u=rng.uniform(-1,1); w=max(0.0,1-abs(u)**spitz); top=basis+hoehe*(0.25+0.75*w)*rng.uniform(0.75,1.0); r=(0.045+0.075*w)*dick*rng.uniform(0.8,1.2); y=basis
        while y<top-r*0.6: L.append((u*breite*0.5*(1-0.25*(y-basis)/max(hoehe,1e-3))+rng.normal(0,0.012),y+r*0.35,rng.normal(0,tz*(0.4+0.6*w)),r*(1-0.25*(y-basis)/max(hoehe,1e-3)))); y+=r*0.85
    return L
def satz():
    """alle Wolken des Atlas: Name -> (x, y, w, h in 1/4096 x 1/2048, Bau, Saat)"""
    R=lambda n: np.random.default_rng(n); P={}
    # Gewitterturm mit Amboss: breiter Schirm aus flachen Ballen über einem mächtigen Stamm
    r=R(3); st=stamm(r,0.50,0.24,13,basis=0.055,tz=0.07,spitz=1.2,dick=0.80)+[(r.normal(-0.02,0.050)+0.02*np.sin(y*20),y,r.normal(0,0.03),r.uniform(0.050,0.085)) for y in np.linspace(0.12,0.37,18)]
    sch=np.array([(np.clip(r.normal(0.03,0.17),-0.36,0.38),0.352+r.uniform(-0.008,0.006),r.normal(0,0.07),r.uniform(0.007,0.017)) for i in range(420)])   # Beutel (Mammatus) unter dem Schirm
    P['CB']=(0,0,2048,1024,dict(stamm=st,basis=0.05,schirm=sch,linsen=[(0.04,0.392,0,0.41,0.026,0.17),(0.03,0.378,0,0.34,0.030,0.14),(0.01,0.355,0,0.22,0.036,0.10),(0.0,0.325,0,0.15,0.045,0.08),(0.13,0.400,0,0.31,0.018,0.13)],tiefe=0.42,kipp=0.12,sig=60,stufen=3,kinder=9,A=(0.066,0.036,0.014),fz=3.2),3)
    r=R(8); P['T1']=(2048,0,1024,1024,dict(stamm=stamm(r,0.66,0.62,14,basis=0.09,tz=0.09,spitz=1.0,dick=1.0),basis=0.085,tiefe=0.50,kipp=0.16,sig=52,fz=2.7),8)
    r=R(15); P['T2']=(3072,0,1024,1024,dict(stamm=stamm(r,0.72,0.44,15,basis=0.09,tz=0.10,spitz=0.8,dick=1.0)+[(0.10+0.04*np.sin(y*13)+dx,y,dx*0.6,0.115-0.09*(y-0.4)) for y in np.linspace(0.34,0.68,8) for dx in (-0.045,0.045)],basis=0.085,tiefe=0.50,kipp=0.16,sig=52,fz=2.7),15)
    for i,(br,ho,n,sd) in enumerate([(0.70,0.27,13,21),(0.74,0.22,14,22),(0.62,0.30,11,24),(0.76,0.19,15,27)]):
        r=R(sd); P['M%d'%(i+1)]=(1024*i,1024,1024,512,dict(stamm=stamm(r,br,ho,n,basis=0.06,tz=0.085,dick=0.80),basis=0.06,tiefe=0.44,kipp=0.24,sig=55,fz=2.9),sd)
    for i,(br,ho,n,sd) in enumerate([(0.82,0.085,20,31),(0.74,0.11,17,35)]):
        r=R(sd); P['H%d'%(i+1)]=(1024*i,1536,1024,512,dict(stamm=stamm(r,br,ho,n,basis=0.16,tz=0.080,dick=0.62),basis=0.15,tiefe=0.36,kipp=0.34,sig=50,fz=3.4,A=(0.070,0.040,0.017),weich=0.026),sd)
    P['L1']=(2048,1536,1024,512,dict(stamm=[],basis=-9,linsen=[(0.0,0.215,0,0.41,0.050,0.17),(0.02,0.265,0,0.30,0.055,0.14),(0.0,0.330,0,0.18,0.030,0.08),(-0.02,0.150,0,0.27,0.014,0.09)],tiefe=0.40,kipp=0.30,sig=46,fz=1.5,A=(0.020,0.010,0.003),weich=0.016),41)
    P['L2']=(3072,1536,1024,512,dict(stamm=[],basis=-9,linsen=[(-0.06,0.215,0,0.36,0.040,0.14),(0.07,0.275,0.01,0.34,0.030,0.13),(0.26,0.170,0,0.17,0.012,0.06),(-0.30,0.300,0,0.12,0.009,0.05)],tiefe=0.38,kipp=0.30,sig=42,fz=1.4,A=(0.022,0.012,0.004),weich=0.017),44)
    return P
if __name__=='__main__':
    from PIL import Image
    was=sys.argv[1]; q=float(sys.argv[2]) if len(sys.argv)>2 else 0.5; P=satz(); N=[k for k in P if was=='alle' or k in was.split(',')]
    for n in N:
        t=time.time(); x,y,w,h,b,sd=P[n]; A=wolke(b,w,h,q,sd); np.save(Z+n+'.npy',A.astype(np.float16)); I=np.hstack([bild(A),bild(A,(-0.3,0.35,-0.85),(0.45,0.42,0.6),(1.0,0.82,0.62),((0.35,0.33,0.6),(0.98,0.68,0.5)))])
        Image.fromarray((I*255).astype(np.uint8)).resize((1024,int(1024*I.shape[0]/I.shape[1])),Image.LANCZOS).save(Z+'w_'+n+'.jpg',quality=92); print(n,round(time.time()-t,1),flush=True)
