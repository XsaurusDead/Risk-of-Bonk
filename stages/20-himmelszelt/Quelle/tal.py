"""tal.py – Nachtlandschaft vor den Schlossfenstern: Rundumblick über Gipfel, Wälder, See und Dörfer im Mondlicht.
Ergebnis oben: Farbe; unten: [Land (0 = Himmel), Lichter (flackern), Wasser (glitzert)]"""
import numpy as np, sys, time
from numba import njit, prange
from rauschen import perlin, worley
from gestirne import fb3, grat
from wolken import Z
from PIL import Image
SEE=-0.62
@njit(cache=True, fastmath=True, inline='always')
def hoehe(x,z,o):
    r=np.sqrt(x*x+z*z); a=np.arctan2(z,x); w=fb3(x*0.045,z*0.045,0.5,3,5); u=x+w*7; v=z-w*7
    g=grat(u*0.050,v*0.050,0.2,o,11); m=min(1.0,max(0.0,(r-9.0+w*8)/17.0)); m=m*m*(3-2*m); h=-0.62+fb3(x*0.16,z*0.16,0.9,min(o,6),23)*1.5+m*(g*g*9.5+1.0)*(0.75+0.5*fb3(x*0.03,z*0.03,0.4,2,33)*2)
    b=np.exp(-((x-2.0)**2/70+(z-9)**2/26))+0.9*np.exp(-((x+13)**2/60+(z+7)**2/34)); return h-b*1.9
@njit(cache=True, parallel=True, fastmath=True)
def male(W,H,lo,hi,mx,my,mz,doerfer):
    O=np.zeros((H,W,3),np.float32); P=np.zeros((H,W,3),np.float32); SS=2
    for j in prange(H):
        for i in range(W):
            for q in range(SS*SS):
                a=(i+(q%SS+0.5)/SS)/W*2*np.pi; e=np.radians(hi+(lo-hi)*(j+(q//SS+0.5)/SS)/H); dx=np.cos(e)*np.cos(a); dz=np.cos(e)*np.sin(a); dy=np.sin(e); y0=3.1; t=0.6; hit=0; pt=t
                for k in range(420):
                    x=dx*t; z=dz*t; y=y0+dy*t; h=hoehe(x,z,4 if t>20 else 5); s=max(h,SEE)
                    if y<s: hit=1; break
                    if y>13.5 and dy>0: break
                    pt=t; t+=max(0.012*t,min((y-s)*0.36,1.6))
                    if t>95: break
                if not hit: continue
                a0=pt; b0=t
                for k in range(9):
                    m=(a0+b0)*0.5; 
                    if y0+dy*m<max(hoehe(dx*m,dz*m,7),SEE): b0=m
                    else: a0=m
                t=b0; x=dx*t; z=dz*t; h=hoehe(x,z,9); nebel=(1-np.exp(-(t/62.0)**1.6))*0.92; lr=0.0; wa=0.0; mond=max(0.0,dx*mx+dy*my+dz*mz)
                hr,hg,hb=0.120+0.10*mond**4,0.150+0.10*mond**4,0.290+0.10*mond**4      # Dunst am Horizont
                if h<=SEE:
                    wa=1.0; rx,ry,rz=dx,-dy,dz; n1=perlin(x*2.2+50,z*5.5+50,0.5,100003,71)*0.030; rx+=n1; f=0.04+0.96*(1-abs(dy))**5; g=max(0.0,rx*mx+ry*my+rz*mz); sp=g**60*0.5; r,gr,b=0.016+f*0.13+sp*0.9,0.030+f*0.17+sp*0.95,0.075+f*0.33+sp*1.05
                    tt=0.4; gsp=0.0
                    for k in range(60):   # Spiegelung der Berge
                        xx=x+rx*tt; zz=z+rz*tt; yy=SEE+ry*tt
                        if yy<hoehe(xx,zz,3): gsp=1.0; break
                        tt+=0.08*tt+0.05
                        if tt>40: break
                    if gsp>0: r=r*0.30+0.010; gr=gr*0.32+0.016; b=b*0.36+0.030
                else:
                    ep=0.0022*t+0.004; hx=hoehe(x+ep,z,9)-h; hz=hoehe(x,z+ep,9)-h; nx=-hx/ep; nz=-hz/ep; nn=1/np.sqrt(nx*nx+1+nz*nz); nx*=nn; nz*=nn; ny=nn; l=max(0.0,nx*mx+ny*my+nz*mz); sh=1.0; tt=0.12
                    for k in range(34):
                        if h+my*tt+0.02<hoehe(x+mx*tt,z+mz*tt,4): sh=0.0; break
                        tt*=1.22; 
                        if tt>14: break
                    sn=min(1.0,max(0.0,(h-1.5+fb3(x*0.5,z*0.5,0.1,4,41)*1.6)*1.1))*min(1.0,max(0.0,(ny-0.42)*4.2)); wd=min(1.0,max(0.0,(2.1-h+fb3(x*0.4,z*0.4,0.6,4,51)*1.6)*1.3))*min(1.0,max(0.0,(ny-0.55)*5))
                    baum=worley(x*7,z*7,0.5,1000003,61); d=0.5+0.5*fb3(x*3,z*3,0.4,4,57); r,gr,b=0.085*d+0.03,0.090*d+0.03,0.115*d+0.035
                    r=r*(1-wd)+wd*(0.026+0.060*(1-baum)*d); gr=gr*(1-wd)+wd*(0.052+0.105*(1-baum)*d); b=b*(1-wd)+wd*(0.055+0.075*(1-baum)*d); r=r*(1-sn)+sn*0.62; gr=gr*(1-sn)+sn*0.70; b=b*(1-sn)+sn*0.86
                    L=l*sh*2.2; am=0.42+0.30*ny; r*=L*0.86+am*0.75; gr*=L*0.95+am*0.85; b*=L*1.10+am*1.25
                    for v in range(doerfer.shape[0]):
                        dd=(x-doerfer[v,0])**2+(z-doerfer[v,1])**2; g=np.exp(-dd/(doerfer[v,2]**2*0.5))
                        if g>0.004 and h<0.45:
                            cz=7.0; ix=np.floor(x*cz); iz=np.floor(z*cz); q1=perlin(ix*0.77+50.3,iz*0.91+50.7,0.5,100003,91); q2=perlin(ix*0.53+80.1,iz*0.61+80.3,0.5,100003,92); fx=x*cz-ix-0.5+q2*0.5; fz=z*cz-iz-0.5; pkt=np.exp(-(fx*fx+fz*fz)*9.0)*(1.0 if q1+g*0.55>0.34 else 0.0); lr+=pkt*2.4*min(1.0,g*2.2); r+=g*0.085+pkt*min(1.0,g*2.2)*1.7; gr+=g*0.048+pkt*min(1.0,g*2.2)*1.02; b+=g*0.014+pkt*min(1.0,g*2.2)*0.36
                tal_=np.exp(-max(0.0,(max(h,SEE)-SEE))*1.15)*(1-np.exp(-t*0.050))*0.30*(0.35+1.1*max(0.0,0.5+fb3(x*0.10,z*0.10,0.2,4,81)*1.4)); r=r*(1-tal_)+tal_*0.150; gr=gr*(1-tal_)+tal_*0.185; b=b*(1-tal_)+tal_*0.315; r=r*(1-nebel)+nebel*hr; gr=gr*(1-nebel)+nebel*hg; b=b*(1-nebel)+nebel*hb
                w=1.0/(SS*SS); O[j,i,0]+=r*w; O[j,i,1]+=gr*w; O[j,i,2]+=b*w; P[j,i,0]+=w; P[j,i,1]+=min(1.0,lr)*w; P[j,i,2]+=wa*(1-nebel)*w
    return O,P
if __name__=='__main__':
    W=int(sys.argv[1]); t=time.time(); m=np.array((-0.52,0.50,0.70)); m/=np.linalg.norm(m); D=np.array([[4.5,7.5,1.7],[-6,6.5,1.5],[-9,-2,1.8],[8,-6,1.7],[-3,-8.5,1.6],[9.5,2,1.6],[0.5,12,1.5],[-11,8,1.4]],np.float64)
    O,P=male(W,W//6,-34.0,26.0,*m,D); np.savez_compressed(Z+'tal.npz',O=O.astype(np.float16),P=P.astype(np.float16)); him=np.array((0.03,0.045,0.12)); C=np.where(P[...,:1]>0,O+him*(1-P[...,:1]),him); Image.fromarray((np.clip(C**0.80,0,1)*255).astype(np.uint8)).save(Z+'tal.jpg',quality=92); print(O.shape,round(time.time()-t,1))
