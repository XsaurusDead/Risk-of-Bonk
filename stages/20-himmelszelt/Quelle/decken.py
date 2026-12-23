"""decken.py – Wolkendecken von unten, kachelbar: Schäfchen (Altocumulus), Gewitterbauch (Mammatus, Rollen), Schneedecke.
Je Decke zwei Bilder gepackt in eins: decke_x_l.jpg = Licht aus drei Himmelsrichtungen (0°, 120°, 240°, 35° hoch), decke_x_d.jpg = [Durchlicht von oben, Tiefe/Beule, Deckung]"""
import numpy as np, sys, time, os
from numba import njit, prange
from rauschen import volumen, tri, perlin, worley
from wolken import vol, Z, D
@njit(cache=True, fastmath=True, inline='always')
def fb(VP,x,y,z,o):
    a=1.0; t=0.0; g=0.0
    for i in range(o): t+=a*tri(VP,x,y,z); g+=a; a*=0.5; x=x*2+0.37; y=y*2+0.11; z=z*2+0.73
    return t/g
@njit(cache=True, parallel=True, fastmath=True)
def feld(art,n,nz,H,VB,VD,VP,s):
    """Dichte [y(Reihe),x,k]; k=0 unten (Betrachter), Kachel = 1; H = Dicke in Kacheln"""
    F=np.zeros((n,n,nz),np.float32)
    for j in prange(n):
        for i in range(n):
            x=i/n; y=j/n; gx=fb(VP,x+s,y,0.13,3)-0.5; gy=fb(VP,x,y+0.4,0.61+s,3)-0.5
            if art==0:      # Schäfchen: Ballen in Reihen, dazwischen Himmel, Felder mit Lücken
                u=x+gx*0.09; v=y+gy*0.09; b=1.0-worley(u*24,v*24,0.5,24,5); c=1.0-worley(u*47+0.3,v*47,0.2,47,9); feldk=fb(VP,x,y,0.3+s,4); w=0.5+0.5*np.sin(6.2831853*(u*7+v*11)+gx*10)
                h=(b*0.62+c*0.46+w*0.18-0.56)*1.7*min(1.0,max(0.0,(feldk-0.26)*3.0))+(feldk-0.52)*0.8
            elif art==1:    # Gewitterbauch: Rollen und Beutel
                u=x+gx*0.16; v=y+gy*0.16; m=1.0-worley(u*7,v*7,0.5,7,3); m2=1.0-worley(u*15+m*0.3,v*15,0.3,15,4); w=0.5+0.5*np.sin(6.2831853*(u*2+v*3)+gy*14); q=fb(VP,x,y,0.7+s,4)
                h=0.10+0.75*(q-0.25)+0.40*m*m*(0.4+0.6*w)+0.20*m2*m2*(0.3+0.7*m)
            else:           # Schneedecke: weiche Wellen, wenig Kontrast
                q=fb(VP,x+gx*0.12,y+gy*0.12,0.2+s,4); w=0.5+0.5*np.sin(6.2831853*(x*3+y*2)+gx*16); h=0.30+0.65*(q-0.2)+0.22*w
            if h<=0: continue
            for k in range(nz):
                z=k/(nz-1); zz=z*H   # 0 unten, 1 oben: die Decke hängt von oben herab bis zur Tiefe h
                t=(1.0-z)
                if art==0: d=h-0.10-abs(z-0.42)*1.25     # Ballen nach oben und unten rund
                else: d=h-t+0.10
                if d<=-0.35: continue
                e=tri(VB,x*3,y*3,zz*3); f=tri(VD,x*8,y*8,zz*8); g=tri(VD,x*21,y*21,zz*21)
                d+=((e-0.5)*0.42+(f-0.5)*0.24+(g-0.5)*0.11)*(1.0 if art==0 else 0.50)
                if d>0: F[j,i,k]=min(1.0,d/(0.70 if art==0 else 0.40))
    return F
@njit(cache=True, parallel=True, fastmath=True)
def schraeg(F,s,dx,dy,unten):
    """optische Tiefe zum Licht: von oben schichtweise herab, je Schicht um (dx,dy) Pixel verschoben (kachelbar)"""
    n,_,nz=F.shape; T=np.zeros_like(F); cur=np.zeros((n,n),np.float32); L=np.sqrt(1.0+dx*dx+dy*dy); fx=dx-np.floor(dx); fy=dy-np.floor(dy); ix=int(np.floor(dx)); iy=int(np.floor(dy))
    for kk in range(nz):
        k=kk if unten else nz-1-kk
        neu=np.empty((n,n),np.float32)
        for j in prange(n):
            for i in range(n):
                a=cur[(j+iy)%n,(i+ix)%n]; b=cur[(j+iy)%n,(i+ix+1)%n]; c=cur[(j+iy+1)%n,(i+ix)%n]; d=cur[(j+iy+1)%n,(i+ix+1)%n]
                o=(a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy; T[j,i,k]=o+F[j,i,k]*s*L*0.5; neu[j,i]=o+F[j,i,k]*s*L
        cur=neu
    return T
@njit(cache=True, parallel=True, fastmath=True)
def schau(F,T,s,A,q):
    """von unten hinauf aufaddiert"""
    n,_,nz=F.shape
    for j in prange(n):
        for i in range(n):
            t=1.0; L=0.0; m=0.0
            for k in range(nz):
                d=F[j,i,k]
                if d<=0: continue
                a=1.0-np.exp(-d*s); o=T[j,i,k]; L+=t*a*(0.50*np.exp(-o)+0.32*np.exp(-o*0.25)+0.18*np.exp(-o*0.06)); m+=t*a*k/(nz-1); t*=1.0-a
                if t<0.004: break
            al=1.0-t; A[j,i,q]=L/max(al,1e-3); A[j,i,5]=al; A[j,i,4]=1.0-m/max(al,1e-3)
def decke(art,n=2048,s=0.0):
    H=[0.055,0.13,0.10][art]; nz=max(24,int([44,64,48][art]*max(0.6,n/2048))); sig=[13.0,9.0,7.0][art]/nz; V=vol(); F=feld(art,n,nz,H,*V,s); A=np.zeros((n,n,6),np.float32); st=H*n/(nz-1)/np.tan(np.radians([35,28,32][art]))
    for q,w in enumerate((0,120,240)): T=schraeg(F,sig,np.cos(np.radians(w))*st,np.sin(np.radians(w))*st,art>0); schau(F,T,sig*(1 if art==0 else 2.2),A,q)   # Gewitter und Schnee: Licht streift vom Horizont her unter die Decke
    T=schraeg(F,sig,0.0,0.0,False); schau(F,T,sig,A,3); return A
if __name__=='__main__':
    from PIL import Image
    n=int(sys.argv[1]); w=[int(x) for x in sys.argv[2].split(',')]
    for art in w:
        t=time.time(); A=decke(art,n); np.save(Z+'decke%d_%d.npy'%(art,n),A.astype(np.float16)); al=A[...,5:6]
        lo,hi,hm=[((0.62,0.70,0.84),(1,0.98,0.94),(0.33,0.58,0.9)),((0.13,0.15,0.20),(0.62,0.66,0.72),(0.5,0.55,0.62)),((0.60,0.66,0.74),(0.95,0.96,0.98),(0.8,0.85,0.9))][art]; k=np.clip((A[...,0:1]*0.75+A[...,3:4]*0.45-0.05) if art==0 else (A[...,0:1]-(0.45 if art==2 else 0.30))*(0.9 if art==2 else 1.5)+A[...,3:4]*(0.5 if art==2 else 0.7),0,1); I=(np.array(lo)*(1-k)+np.array(hi)*k)*al+np.array(hm)*(1-al)
        Image.fromarray((np.clip(I,0,1)*255).astype(np.uint8)).resize((900,900),Image.LANCZOS).save(Z+'decke%d.jpg'%art,quality=90); print(art,round(time.time()-t,1),[round(float(A[...,i].mean()),2) for i in range(6)],flush=True)
