# nahkorn.py: kachelbares Nahbild für Mauerwerk, Putz und Holz. Rot/Grün = Neigung (wie Relief), Blau = Helligkeit (Mittel 0.526, passend zu KORN in hd.js)
import numpy as np, sys
from PIL import Image
n=512; r=np.random.default_rng(7); fx=np.fft.fftfreq(n)*n; FX,FY=np.meshgrid(fx,fx); F=np.hypot(FX,FY); F[0,0]=1
def band(lo,hi,p,seed):
    q=np.random.default_rng(seed); W=np.fft.fft2(q.standard_normal((n,n)))*F**-p*np.exp(-(lo/F)**4)*np.exp(-(F/hi)**4); W[0,0]=0; z=np.real(np.fft.ifft2(W)); return z/z.std()
h=0.55*band(5,40,.9,1)+0.55*band(24,150,.5,2)+0.28*band(90,230,0,3)
def tupfen(zahl,r0,r1,tief,seed):   # Poren
    q=np.random.default_rng(seed); z=np.zeros((n,n))
    for _ in range(zahl):
        x,y,R,e,w,t=q.random()*n,q.random()*n,q.uniform(r0,r1)*(q.random()**1.5*.8+.4),q.uniform(.55,1),q.random()*3.14,q.uniform(.4,1); k=int(R*3)+2; X=np.arange(int(x)-k,int(x)+k+1); Y=np.arange(int(y)-k,int(y)+k+1); A,B=np.meshgrid(X-x,Y-y); u=(A*np.cos(w)+B*np.sin(w))/R; v=(-A*np.sin(w)+B*np.cos(w))/(R*e); d=np.sqrt(u*u+v*v); z[np.ix_(Y%n,X%n)]=np.minimum(z[np.ix_(Y%n,X%n)],-t*np.clip(1.25-d,0,1)**.7)
    return z*tief
por=tupfen(240,1.4,3.4,1.9,4)+tupfen(1300,.8,1.6,1.2,5)
def risse(zahl,lang,seed):
    q=np.random.default_rng(seed); z=np.zeros((n,n))
    for _ in range(zahl):
        x,y,w=q.random()*n,q.random()*n,q.random()*6.28; L=int(q.uniform(.4,1)*lang)
        for i in range(L):
            w+=q.normal()*.16; x+=np.cos(w)*.7; y+=np.sin(w)*.7; f=np.sin(np.pi*(i+1)/(L+1))**.5
            for dx in (0,1):
                for dy in (0,1): X=int(np.floor(x))+dx; Y=int(np.floor(y))+dy; a=(1-abs(x-X))*(1-abs(y-Y)); z[Y%n,X%n]=min(z[Y%n,X%n],-f*max(a,0)**.6)
    return z
H=h*.62+por
gx=(np.roll(H,-1,1)-np.roll(H,1,1))/2; gy=(np.roll(H,-1,0)-np.roll(H,1,0))/2
nx=-gx*.42; ny=gy*.42; l=np.sqrt(nx*nx+ny*ny+1); R=.5+.5*nx/l; G=.5+.5*ny/l
from numpy.fft import fft2,ifft2
tief=np.real(ifft2(fft2(H)*(1-np.exp(-(F/7)**2))))   # keine großen Flecken, sonst sieht man die Kachel
B=.526+np.clip(tief/tief.std(),-3.2,2.2)*.085; B+=.526-B.mean()
im=Image.fromarray((np.clip(np.stack([R,G,B],2),0,1)*255+.5).astype('uint8')); im.save('korn/nahkorn.png')
for q in (70,80,88): im.save(f'korn/nahkorn_{q}.webp',quality=q,method=6)
a=np.asarray(im)/255.; print(a.mean((0,1)),a.std((0,1)))
