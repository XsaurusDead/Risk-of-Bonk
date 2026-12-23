"""tiefe.py – Galaxien, Nebel, Sternhaufen (additiv, Rand schwarz), Milchstraßen-Rundbild, Schwarzes Loch (Lichtbahnen), Korona"""
import numpy as np, sys, time
from numba import njit, prange
from scipy.ndimage import gaussian_filter
from rauschen import perlin, worley
from gestirne import fb3, grat, farbe, feld, kugelnetz
from wolken import Z
from PIL import Image
def netz(N): y,x=np.mgrid[1:-1:N*1j,-1:1:N*1j]; return x.astype(np.float32),y.astype(np.float32)
@njit(cache=True, parallel=True, fastmath=True)
def flach(X,Y,f,o,s,art,wp):
    H,W=X.shape; O=np.empty((H,W),np.float32)
    for j in prange(H):
        for i in range(W):
            x=X[j,i]*f; y=Y[j,i]*f; a=fb3(x,y,0.3,5,s+60)*wp; b=fb3(x+7,y+3,0.8,5,s+70)*wp
            O[j,i]=fb3(x+a,y+b,0.5,o,s,0.55) if art==0 else grat(x+a,y+b,0.5,o,s)
    return O
def sterne(N,n,rng,x,y,hell,farb,s0=0.55):
    I=np.zeros((N,N,3),np.float32); px=((x+1)/2*N); py=((1-y)/2*N); ok=(px>2)&(px<N-3)&(py>2)&(py<N-3)
    for a,b,h,c in zip(px[ok],py[ok],hell[ok],farb[ok]):
        i,j=int(a),int(b); fx,fy=a-i,b-j; w=np.array([[(1-fx)*(1-fy),fx*(1-fy)],[(1-fx)*fy,fx*fy]])[...,None]*h*c; I[j:j+2,i:i+2]+=w
    return I
def tint(rng,n,blau=0.5): t=rng.uniform(size=n)[:,None]; return np.where(t<blau,np.array((0.70,0.82,1.0)),np.where(t<blau+0.3,np.array((1.0,0.97,0.90)),np.array((1.0,0.78,0.55))))
def blende(I,N,a=0.80,b=0.99): x,y=netz(N); r=np.sqrt(x*x+y*y); k=np.clip((b-r)/(b-a),0,1); return I*(k*k*(3-2*k))[...,None]
def spirale(N,s,arme=2,steil=0.28,balken=0.0,kern=(1.0,0.84,0.58)):
    x,y=netz(N); r=np.sqrt(x*x+y*y)+1e-4; a=np.arctan2(y,x); rng=np.random.default_rng(s); n=flach(x,y,3.2,6,s,0,0.5); n2=flach(x,y,8.0,6,s+11,1,0.4)
    ph=a*arme-np.log(r/0.05)/steil*1.0*arme*0.5+n*2.1; arm=np.clip(0.5+0.5*np.cos(ph),0,1)**2.2; arm2=np.clip(0.5+0.5*np.cos(ph*2+1.3),0,1)**4*0.30
    sch=np.exp(-r*3.0)*1.25; d=(arm+arm2)*sch*np.clip((r-0.05-balken*0.3)*8,0,1)*np.clip((0.95-r)*4,0,1); st=np.clip(0.5+0.5*np.cos(ph+0.85),0,1)**5*np.clip(n2*1.5-0.35,0,1)*np.clip((r-0.06)*7,0,1); d=d*(0.45+1.0*np.clip(n2,0,1))*(1-0.80*st)
    C=d[...,None]*np.array((0.50,0.66,1.0))*1.5+(np.exp(-r*4.5)*(1-0.55*st)*np.clip(0.75+n*0.6,0,1))[...,None]*np.array((0.95,0.76,0.60))*0.80
    k=np.exp(-(r/0.075)**1.1)*1.7+np.exp(-(r/0.19)**1.3)*0.55*(1-0.35*st); C+=k[...,None]*np.array(kern)
    if balken: xb,yb=x*np.cos(0.5)+y*np.sin(0.5),-x*np.sin(0.5)+y*np.cos(0.5); C+=(np.exp(-(np.abs(xb)/balken)**4-(yb/0.055)**2)*0.75*(1-0.4*np.clip(n2,0,1)))[...,None]*np.array((1.0,0.80,0.55))
    m=int(N*N*0.05); q=rng.uniform(-1,1,(m,2)); I=((1-q[:,1])/2*(N-1)).astype(int); J=((q[:,0]+1)/2*(N-1)).astype(int); p=(d[I,J]*1.6+0.05*np.exp(-np.hypot(q[:,0],q[:,1])*3)); w=rng.uniform(size=m)<p; q=q[w]; n_=len(q); C+=sterne(N,n_,rng,q[:,0],q[:,1],rng.pareto(2.2,n_)*0.22+0.06,tint(rng,n_,0.72))
    m=2600; q=rng.uniform(-1,1,(m,2)); I=((1-q[:,1])/2*(N-1)).astype(int); J=((q[:,0]+1)/2*(N-1)).astype(int); w=rng.uniform(size=m)<arm[I,J]**3*sch[I,J]*1.6*(np.hypot(q[:,0],q[:,1])>0.15); q=q[w]; hii=sterne(N,len(q),rng,q[:,0],q[:,1],rng.uniform(8,34,len(q))*(N/1024)**2,np.repeat(np.array([[1.0,0.34,0.52]]),len(q),0)); C+=gaussian_filter(hii,(N/330,N/330,0))+gaussian_filter(hii,(N/120,N/120,0))*0.6
    return blende(C,N)
def sombrero(N,s=4):
    x,y=netz(N); r=np.sqrt(x*x+(y*1.0)**2); rng=np.random.default_rng(s); n=flach(x,y*4,3.0,6,s,1,0.4); n2=flach(x,y*3,5.0,6,s+3,0,0.4); C=(np.exp(-np.sqrt((x/0.20)**2+(y/0.15)**2)*1.55)*1.55)[...,None]*np.array((1,0.88,0.68)); el=np.sqrt(x*x+(y/0.17)**2)
    sch=np.exp(-((el-0.45)/0.32)**2)*0.42+np.exp(-el*2.6)*0.5; C+=(sch*(0.65+0.6*n))[...,None]*np.array((0.86,0.82,0.86)); vorn=np.where(y<0.012,1.0,0.12); st=np.exp(-((el-0.66)/0.085)**2)*vorn*np.clip(0.72+n*0.55+n2*0.5,0,1); st2=np.exp(-((el-0.50)/0.03)**2)*vorn*np.clip(n,0,1)*0.6
    C*=(1-np.clip(st*0.93+st2,0,0.95))[...,None]*np.array((1,1,1))+np.clip(st,0,1)[...,None]*np.array((0.22,0.11,0.06)); C+=(np.exp(-((el-0.80)/0.10)**2)*0.10*(0.5+n))[...,None]*np.array((0.7,0.8,1.0)); m=2600; q=rng.normal(0,1,(m,2))*np.array((0.30,0.17)); C+=sterne(N,m,rng,q[:,0],q[:,1],rng.pareto(2.4,m)*0.10+0.03,tint(rng,m,0.3)); return blende(C,N)
def nebel(N,s,F,form='rose'):
    """Leuchtnebel: Gas in drei Farben, Staub davor, heiße Sterne innen"""
    x,y=netz(N); r=np.sqrt(x*x+y*y); a=np.arctan2(y,x); rng=np.random.default_rng(s); n=flach(x,y,1.7,8,s,0,1.3); r0=r; r=r*(1+0.55*flach(x,y,1.25,4,s+31,0,0.8)) if form in('rose','schleier') else r; g=flach(x,y,2.6,8,s+5,1,1.0); f=flach(x,y,6.0,7,s+9,1,0.7); h=flach(x,y,1.1,6,s+13,0,1.6)
    if form=='rose': hu=np.exp(-((r-0.40-0.16*n)/0.26)**2)*(0.55+0.9*g); inn=np.exp(-(r/0.30)**2)*0.42; hu=hu*np.clip(1.25-r0*1.15+n*0.6,0.0,1.2); st=np.clip((h+0.10)*3.4,0,1)*np.clip((r-0.12)*3,0,1)
    elif form=='saeulen':
        px=np.stack([np.exp(-((x-c-0.10*np.sin(y*3+c*7)-0.05*n)/(w*(0.55+0.45*np.clip(0.9-y+c,0,1.5))))**2)*np.clip((t-y+0.12*g)*7,0,1) for c,w,t in ((-0.26,0.115,0.52),(0.05,0.085,0.24),(0.30,0.075,0.02))],0).max(0)
        hu=np.exp(-(r/0.62)**2)*(0.34+0.75*g); inn=np.exp(-((x-0.1)**2+(y-0.45)**2)/0.10)*0.55; st=np.clip(px*1.25*(0.75+0.5*g),0,1)
    elif form=='auge':
        w=np.cos(a*2)*0.05+n*0.05; hu=np.exp(-((r-0.36-w)/0.070)**2)*(0.7+0.8*f)+np.exp(-((r-0.52-w*1.5)/0.11)**2)*0.40*(0.3+g); inn=np.exp(-(r/0.24)**3)*0.42*(0.6+0.6*g); st=np.exp(-((r-0.36)/0.3)**2)*np.clip(f-0.62,0,1)*1.2; hu*=0.72+0.28*np.cos(a*46+n*9)*np.clip((r-0.34)*6,0,1)*np.clip((0.62-r)*6,0,1)
    else: hu=np.clip(g*1.35-0.42,0,1)**1.7*np.exp(-(r/0.62)**4)*1.4; inn=np.clip(f*1.3-0.5,0,1)**2*np.exp(-(r/0.5)**2)*0.9; st=np.zeros_like(r)
    A,B,Cc=[np.array(q,np.float32) for q in F]; t=np.clip(0.5+h*1.5,0,1)[...,None]; C=hu[...,None]*(A*(1-t)+B*t)*0.95+inn[...,None]*Cc; C*=(1-0.90*st)[...,None]
    if form=='saeulen': ed=np.clip(gaussian_filter(st,N/260)-st*0.55,0,1)*2.0; ed*=np.clip(np.gradient(gaussian_filter(-st,N/180),axis=0)*-N/14+0.25,0,1); C+=ed[...,None]*np.array((1.0,0.72,0.42))+st[...,None]*np.array((0.20,0.10,0.06))*np.clip(g,0,1)[...,None]
    m=900; q=rng.uniform(-0.95,0.95,(m,2)); C+=sterne(N,m,rng,q[:,0],q[:,1],rng.pareto(1.6,m)*0.25+0.1,tint(rng,m,0.55)); m=16; q=rng.normal(0,0.22 if form!='saeulen' else 0.4,(m,2)); q[0]=0; big=sterne(N,m,rng,q[:,0],q[:,1],rng.uniform(12,60,m)*(N/1024)**2,np.repeat(np.array([[0.8,0.9,1.0]]),m,0)); C+=gaussian_filter(big,(N/900,N/900,0))*0.9+gaussian_filter(big,(N/150,N/150,0))*0.8
    return blende(np.clip(C,0,None),N,0.62,0.97)
def haufen(N,s=8):
    x,y=netz(N); rng=np.random.default_rng(s); q=np.vstack([rng.normal(0,0.20,(9,2))*np.array((1.3,0.9)),rng.normal(0,0.33,(240,2))]); h=np.concatenate([rng.uniform(30,90,9),rng.pareto(1.5,240)*0.7+0.3])*(N/1024)**2; b=sterne(N,len(q),rng,q[:,0],q[:,1],h,np.repeat(np.array([[0.66,0.82,1.0]]),len(q),0)); g=flach(x*0.6+y*0.8,(-x*0.8+y*0.6)*3,2.4,7,s,1,0.5); C=gaussian_filter(b,(N/1100,N/1100,0))*1.4+gaussian_filter(b,(N/200,N/200,0))*1.4; C+=gaussian_filter(b,(N/24,N/24,0))*26*(0.25+0.9*np.clip(g,0,1))[...,None]*np.array((0.55,0.75,1.1)); return blende(C,N,0.7,0.98)
def tafel(N):
    T=[spirale(N,3,2,0.27),spirale(N,17,2,0.36,0.24),sombrero(N),nebel(N,21,((1.0,0.26,0.42),(0.72,0.30,0.95),(0.35,0.75,1.0)),'rose'),nebel(N,33,((0.30,0.72,0.86),(0.95,0.58,0.26),(0.55,0.95,1.0)),'saeulen'),nebel(N,45,((1.0,0.40,0.22),(1.0,0.66,0.30),(0.25,0.85,0.95)),'auge'),nebel(N,57,((0.25,0.80,1.0),(1.0,0.34,0.44),(0.60,0.90,1.0)),'schleier'),haufen(N)]
    return np.vstack([np.hstack(T[:4]),np.hstack(T[4:])])
def weich(C,k=1.25): return 1-np.exp(-np.clip(C,0,None)*k)
def milch(W=4096):
    """Rundbild (Länge, Breite): Sternenband mit Staub, Sternwolken und roten Nebeln, dazu Zehntausende schwacher Sterne"""
    H=W//2; X,Y,Q=kugelnetz(W,H); 
    n=np.array((0.42,0.55,0.72)); n/=np.linalg.norm(n); e=np.cross(n,(0,1,0)); e/=np.linalg.norm(e); f=np.cross(n,e); b=X*n[0]+Y*n[1]+Q*n[2]; l=np.arctan2(X*f[0]+Y*f[1]+Q*f[2],X*e[0]+Y*e[1]+Q*e[2])
    A=feld(X,Y,Q,2.2,7,3,2); G=feld(X,Y,Q,4.2,8,9,1); K=feld(X,Y,Q,1.3,5,25,0); hell=0.42+0.58*np.exp(-(l/0.75)**2); br=0.17+0.10*np.exp(-(l/0.5)**2); bb=b+A*0.10
    # Staub: weiche, verwirbelte Schwaden statt dünner Adern; am dichtesten in der Mittelebene, nach außen ausgefranst
    wx=feld(X,Y,Q,2.6,5,61,0)*0.16; wy=feld(X,Y,Q,2.6,5,67,0)*0.16; wz=feld(X,Y,Q,2.6,5,71,0)*0.16; X2,Y2,Q2=(X+wx).astype(np.float32),(Y+wy).astype(np.float32),(Q+wz).astype(np.float32)
    S1=feld(X2,Y2,Q2,3.4,8,73,2); S2=feld(X2,Y2,Q2,8.5,7,79,2); norm=lambda q: (q-q.mean())/q.std(); S1=norm(S1); S2=norm(S2)
    st=np.exp(-((bb-0.012+0.05*K)/(br*0.50))**2)*np.clip(0.52+S1*0.34+S2*0.16,0,1)**1.6*1.25+np.exp(-(bb/(br*1.15))**2)*np.clip(S1*0.30+S2*0.24-0.22,0,1)*0.9; st=0.84*np.tanh(np.clip(st,0,3)*0.95)
    band=np.exp(-(bb/br)**2)*hell; kern=np.exp(-(l/0.42)**2-(bb/0.15)**2)
    C=band[...,None]*(np.array((0.34,0.40,0.62))*(0.62+0.55*np.clip(G,0,1)+0.10*S2)[...,None])*1.10+kern[...,None]*np.array((0.86,0.60,0.42))*0.85; C*=(1-st[...,None]*np.array((0.72,0.84,0.94))); C+=(np.exp(-(bb/(br*2.6))**2)*0.055)[...,None]*np.array((0.5,0.55,0.95))
    # leuchtende Wasserstoffnebel: einzelne rosa Wolken entlang des Bandes, mit hellem Kern
    ho=np.random.default_rng(8)
    for k in range(26):
        lo=ho.normal(0,1.1); bo=ho.normal(0,0.055); gr=ho.uniform(0.018,0.060); d=np.sqrt(((l-lo+np.pi)%(2*np.pi)-np.pi)**2+(bb-bo)**2)/gr; h=np.exp(-d**1.5)*np.clip(0.75+S2*0.35+S1*0.15,0,1.6)*ho.uniform(0.30,0.75); C+=h[...,None]*np.array((1.0,0.26+0.12*ho.uniform(),0.44))*0.62+(np.exp(-(d*2.4)**2)*0.30)[...,None]*np.array((0.75,0.80,1.0))
    bl=np.clip(feld(X,Y,Q,1.6,6,41,2)*2.4-0.40,0,1); C+=bl[...,None]*np.array((0.05,0.09,0.20))+np.clip(feld(X,Y,Q,1.4,6,47,2)*2.4-0.45,0,1)[...,None]*np.array((0.14,0.04,0.17))
    rng=np.random.default_rng(2); m=int(150000*(W/4096)**2); v=rng.normal(size=(m*3,3)); v/=np.linalg.norm(v,axis=1)[:,None]; bq=v@n; lo=np.arctan2(v@f,v@e); p=0.16+0.84*np.exp(-(bq/0.24)**2)*(0.5+0.5*np.exp(-(lo/0.9)**2)); v=v[rng.uniform(size=len(v))<p][:m]; lon=np.arctan2(v[:,2],v[:,0])%(2*np.pi); la=np.arcsin(v[:,1]); px=lon/(2*np.pi)*W; py=(0.5-la/np.pi)*H; h=np.minimum(rng.pareto(2.0,len(v))*0.10+0.05,1.2)/np.maximum(0.25,np.cos(la))**0.5; c=tint(rng,len(v),0.5); I=np.zeros((H,W,3),np.float32); i=np.floor(px).astype(int); j=np.floor(py).astype(int); fx=(px-i)[:,None]; fy=(py-j)[:,None]
    q=(1-0.7*st[np.clip(j,0,H-1),i%W])[:,None]*h[:,None]*c
    for dx,dy,w in ((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)): np.add.at(I,(np.clip(j+dy,0,H-1),(i+dx)%W),q*w)
    return weich(C*1.55+I*1.15,1.15)
@njit(cache=True, parallel=True, fastmath=True)
def bahnen(N,rin,rout,neigung,weit):
    """Lichtbahnen um ein Schwarzes Loch (Schwarzschild, rs = 1): je Bildpunkt erster und zweiter Treffer auf der Scheibe und Ablenkung des Hintergrunds.
    Ergebnis: [r1, cos, sin, Rotverschiebung | r2, cos, sin, g2 | ex, ey, ez, gefangen]"""
    O=np.zeros((N,N,12),np.float32); ci=np.cos(neigung); si=np.sin(neigung); D=60.0
    for j in prange(N):
        for i in range(N):
            u=(2*(i+0.5)/N-1)*weit; v=(1-2*(j+0.5)/N)*weit
            # Kamera bei (0, D sin, D cos), blickt zum Ursprung; Scheibe in der Ebene y = 0
            px=u; py=D*si+v*ci; pz=D*ci-v*si; vx=0.0; vy=-si; vz=-ci; tr=0; hx=py*vz-pz*vy; hy=pz*vx-px*vz; hz=px*vy-py*vx; h2=hx*hx+hy*hy+hz*hz; gef=0.0
            for s in range(6000):
                r2=px*px+py*py+pz*pz; r=np.sqrt(r2)
                if r<1.0: gef=1.0; break
                if r>D*1.6 and s>50: break
                dt=min(0.5,0.028*r) if r>1.6 else 0.02; k=-1.5*h2/(r2*r2*r); ax=k*px; ay=k*py; az=k*pz; qx=px+vx*dt*0.5; qy=py+vy*dt*0.5; qz=pz+vz*dt*0.5; wx=vx+ax*dt*0.5; wy=vy+ay*dt*0.5; wz=vz+az*dt*0.5
                r2=qx*qx+qy*qy+qz*qz; r=np.sqrt(r2); k=-1.5*h2/(r2*r2*r); nx=px+wx*dt; ny=py+wy*dt; nz=pz+wz*dt; vx+=k*qx*dt; vy+=k*qy*dt; vz+=k*qz*dt
                if (py>0)!=(ny>0):
                    f=py/(py-ny); cx=px+(nx-px)*f; cz=pz+(nz-pz)*f; R=np.sqrt(cx*cx+cz*cz)
                    if R>rin and R<rout and tr<2:
                        w=1.0/np.sqrt(2.0*R*R*R)*R; bx=-cz/R*w; bz=cx/R*w; sv=np.sqrt(vx*vx+vy*vy+vz*vz); cosw=-(vx*bx+vz*bz)/(sv*max(w,1e-6)); be=min(0.7,np.sqrt(0.5/max(R-1.0,0.3))); g=np.sqrt(1-be*be)/(1-be*cosw)*np.sqrt(max(0.05,1-1.0/R)); q=tr*4; O[j,i,q]=(R-rin)/(rout-rin); O[j,i,q+1]=cx/R; O[j,i,q+2]=cz/R; O[j,i,q+3]=g; tr+=1
                        if tr==1 and O[j,i,0]==0: O[j,i,0]=1e-3
                px=nx; py=ny; pz=nz
            sv=np.sqrt(vx*vx+vy*vy+vz*vz); O[j,i,8]=vx/sv; O[j,i,9]=vy/sv; O[j,i,10]=vz/sv; O[j,i,11]=gef
    return O
def lochbild(O):
    """Vorschau der Scheibe"""
    I=np.zeros(O.shape[:2]+(3,),np.float32)
    for q in (4,0):
        r=O[...,q]; a=np.arctan2(O[...,q+2],O[...,q+1]); m=r>0; n=0.6+0.4*np.sin(a*3+r*34)*np.sin(r*60); h=np.clip(1-r,0,1)**1.4*np.clip(r*22,0,1)*n*O[...,q+3]**3*1.6; C=np.stack([h*1.3,h*0.62*O[...,q+3],h*0.22*O[...,q+3]**2],-1); al=np.clip(1.6*(1-r),0,1)[...,None]*m[...,None]; I=I*(1-al*0.7)+C*m[...,None]
    return weich(I,1.6)
def korona(N=1024,s=4):
    """Sonnenkorona: Strahlen, Schleifen, Helmstrahlen; [Korona, feine Fäden, Protuberanzen]; Sonnenrand bei r = 0.25"""
    x,y=netz(N); r=np.sqrt(x*x+y*y); a=np.arctan2(y,x); R=0.25; q=np.maximum(r/R,1.0); rng=np.random.default_rng(s); ca,sa=np.cos(a),np.sin(a)
    n=feld(ca.astype(np.float32),sa.astype(np.float32),(np.log(q)*0.25).astype(np.float32),2.2,5,s,0); f=feld((ca+n*0.05).astype(np.float32),(sa-n*0.05).astype(np.float32),(np.log(q)*0.10).astype(np.float32),17,5,s+9,1); f2=feld((ca+n*0.08).astype(np.float32),(sa).astype(np.float32),(np.log(q)*0.12).astype(np.float32),42,4,s+19,1)
    helm=np.zeros_like(r)
    for w,b,l in ((0.25,0.30,1.0),(2.75,0.26,0.9),(3.65,0.20,0.75),(5.75,0.22,0.8),(1.35,0.12,0.45),(4.6,0.12,0.5)): d=np.arctan2(np.sin(a-w),np.cos(a-w)); helm+=l*np.exp(-(d/(b*(0.35+0.65/q**1.4)))**2)
    k=np.exp(-(q-1)*3.0)*0.95+helm*np.exp(-(q-1)*1.05)*0.55*(0.55+0.6*np.clip(f,0,1))+np.exp(-(q-1)*1.7)*0.35*(0.4+0.8*np.clip(f,0,1)); fd=np.clip(f*0.6+f2*0.6-0.35,0,1)*(np.exp(-(q-1)*1.5)*(0.5+helm*0.7)); out=np.clip((r/R-0.985)*40,0,1); rd=np.clip((0.99-r)*5,0,1)
    p=np.zeros_like(r)
    for w,h,b in ((0.9,0.10,0.10),(2.1,0.07,0.07),(3.3,0.13,0.08),(4.2,0.06,0.12),(5.2,0.09,0.06),(6.0,0.05,0.10)): d=np.arctan2(np.sin(a-w),np.cos(a-w))/b; t=(q-1)/h; e=np.sqrt(d*d+t*t); p=np.maximum(p,np.exp(-((e-0.75+n*0.3)/0.22)**2)*np.clip(1.3-t*0.6,0,1)*(0.5+0.8*np.clip(f2,0,1)))
    p+=np.exp(-((q-1.0)/0.012)**2)*0.9; return np.clip(np.stack([k*out*rd,fd*out*rd,np.clip(p,0,1)*out],-1),0,1)
if __name__=='__main__':
    t=time.time(); w=sys.argv[1]; n=int(sys.argv[2]); sp=lambda I,q,b=None: (np.save(Z+q+'.npy',I.astype(np.float16)),Image.fromarray((np.clip(I,0,1)*255).astype(np.uint8)).save(Z+q+'.jpg',quality=92))
    if w=='tafel': sp(weich(tafel(n)),'tafel')
    if w=='milch': sp(milch(n),'milch')
    if w=='loch': O=bahnen(n,2.2,9.0,np.radians(11),11.0); np.save(Z+'loch.npy',O); Image.fromarray((np.clip(lochbild(O),0,1)*255).astype(np.uint8)).save(Z+'loch.jpg',quality=92)
    if w=='korona': K=korona(n); np.save(Z+'korona.npy',K.astype(np.float16)); C=K[...,0:1]*np.array((0.86,0.82,1.0))+K[...,1:2]*np.array((0.9,0.85,1.0))*0.7+K[...,2:3]*np.array((1.0,0.30,0.40)); Image.fromarray((np.clip(C,0,1)*255).astype(np.uint8)).save(Z+'korona.jpg',quality=92)
    print(w,round(time.time()-t,1))
