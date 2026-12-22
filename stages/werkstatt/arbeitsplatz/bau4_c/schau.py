import sys; av=sys.argv; sys.argv=['x']; exec(open('/tmp/claude-0/s/770833075347/scratchpad/bau4_c/mass.py').read().split("nur=[")[0]); sys.argv=av
from numba import njit; from PIL import Image, ImageDraw
TX=[p for p in glob.glob(S0+'/bau4*/**/*Farbe*',recursive=True)]
T=np.asarray(Image.open(TX[0]).convert('RGB')).astype(np.float32)/255; T=T**2.2
LEUCHT={'flamme','aqua','lila','gruen','gluehen','sonne','licht'}
@njit(cache=True,fastmath=True)
def malen(X,W,C,N,U,L,T,h,w,bild,zb):
    H_,W_=T.shape[0],T.shape[1]; li=np.array([0.45,0.75,0.48]); li=li/np.sqrt((li**2).sum())
    for f in range(len(X)):
        a,b,c=X[f,0],X[f,1],X[f,2]
        if W[f,0]<=0.01 or W[f,1]<=0.01 or W[f,2]<=0.01: continue
        ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if ar>=0: continue
        x0=max(0,int(min(a[0],b[0],c[0]))); x1=min(w-1,int(max(a[0],b[0],c[0]))+1); y0=max(0,int(min(a[1],b[1],c[1]))); y1=min(h-1,int(max(a[1],b[1],c[1]))+1)
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                px,py=x+.5,y+.5; l1=((px-a[0])*(c[1]-a[1])-(py-a[1])*(c[0]-a[0]))/ar; l2=((b[0]-a[0])*(py-a[1])-(b[1]-a[1])*(px-a[0]))/ar; l0=1-l1-l2
                if l0<0 or l1<0 or l2<0: continue
                q0,q1,q2=l0/W[f,0],l1/W[f,1],l2/W[f,2]; s=q0+q1+q2; z=1/s
                if z>=zb[y,x] and L[f]<2: continue
                if z>=zb[y,x]: continue
                q0/=s;q1/=s;q2/=s; u=q0*U[f,0,0]+q1*U[f,1,0]+q2*U[f,2,0]; v=q0*U[f,0,1]+q1*U[f,1,1]+q2*U[f,2,1]; t=T[int((v%1)*H_)%H_,int((u%1)*W_)%W_]
                n=q0*N[f,0]+q1*N[f,1]+q2*N[f,2]; n=n/max(1e-6,np.sqrt((n**2).sum())); d=max(0.0,(n*li).sum()); e=1.35 if L[f]>=1 else 0.42+0.16*n[1]+0.95*d
                if L[f]==5 or L[f]==6:
                    o=0.42 if L[f]==5 else 0.10
                    for k in range(3): bild[y,x,k]=bild[y,x,k]*(1-o)+o*(q0*C[f,0,k]+q1*C[f,1,k]+q2*C[f,2,k])*(0.42+0.16*n[1]+0.95*d+0.05)
                    continue
                if L[f]>=2:
                    for k in range(3): bild[y,x,k]+=0.35*(q0*C[f,0,k]+q1*C[f,1,k]+q2*C[f,2,k])
                    continue
                zb[y,x]=z
                for k in range(3): bild[y,x,k]=(q0*C[f,0,k]+q1*C[f,1,k]+q2*C[f,2,k])*t[k]*e
def netze(a,t):
    out=list(a.fest.kopie() for _ in (0,))+[w['m'] for w in a.wiegt]+[w['m'] for w in a.tuecher]
    for p in a.teile:
        m=p['m']
        if t is not None and p['mo'] is not None:
            mo=p['mo']; m=m.kopie(); q=mo(t); P=m.P-p['pivot']; P=P*q.get('s',1); x,y,z,w=np.asarray(q.get('r',[0,0,0,1]),float); R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); m.P=P@R.T+p['pivot']+q.get('t',0); m.N=m.N@R.T
        out.append(m)
    return [m for m in out if len(m.F)]
def bild(name,art,px,dirn=(.8,.35,1),t=None,zoom=1.0):
    e=teile.REG[name]; k=dict(e['k']); k.pop('stufen',0); k.pop('fein',None); S.art=art; S.q=ding.STUFEN[art][0]; S.spar=False; S.rng=np.random.default_rng(zlib.crc32(name.encode())); a=ding.Ding(name,e['de'],e['gruppe'],e['ersetzt'],e['note'],**k); e['fn'](a); NN=netze(a,t); Q=np.concatenate([m.P[np.unique(m.F)] for m in NN]); lo,hi=Q.min(0),Q.max(0); ce=(lo+hi)/2; r=np.linalg.norm(hi-lo)/2; d=np.asarray(dirn,float); d/=np.linalg.norm(d); au=ce+d*r*3.0/zoom; zz=d; xx=np.cross([0,1,0],zz); xx/=np.linalg.norm(xx); yy=np.cross(zz,xx); f=px*1.42*1.0
    B=np.empty((px,px,3),np.float64); B[:]=(np.linspace(0,1,px)[:,None,None]*np.array([.12,.10,.06])+np.array([.36,.50,.66])); zb=np.full((px,px),1e9); n=0
    lm=np.array([5 if s=='dunst' else 6 if s=='strahl' else 3 if s=='licht' else 1 if s in LEUCHT else 0 for s in bau.MATS]) if hasattr(bau,'MATS') else np.zeros(99,int); G=[]
    for m in NN:
        P=(m.P-au)@np.stack([xx,yy,zz],1); w=-P[:,2]; X=np.stack([px/2+f*P[:,0]/w,px/2-f*P[:,1]/w],1); G.append((X[m.F],w[m.F],m.C[m.F],m.N[m.F],m.U[m.F],lm[m.K])); n+=len(m.F)
    G=[np.concatenate(x).astype(np.float64) for x in zip(*G)]; o=np.argsort(G[5],kind='stable'); G=[g[o] for g in G]; malen(*G[:5],G[5].astype(np.int64),T,px,px,B,zb); I=Image.fromarray((np.clip(B,0,1)**(1/2.2)*255).astype(np.uint8)); ImageDraw.Draw(I).text((4,px-13),f'{name} {art} {n}',fill=(255,255,255)); return I
if __name__=='__main__':
    out,sp,px=av[1],int(av[2]),int(av[3]); L=av[4:]; J=[]
    for q in L:
        q=q.split(':'); 
        try: J.append(bild(q[0],q[1] if len(q)>1 and q[1] else 'voll',px,eval(q[2]) if len(q)>2 and q[2] else (.8,.35,1),float(q[3]) if len(q)>3 and q[3] else None,float(q[4]) if len(q)>4 else 1.0))
        except Exception: traceback.print_exc(limit=-2); J.append(Image.new('RGB',(px,px)))
    I=Image.new('RGB',(sp*px,px*((len(J)+sp-1)//sp)))
    for i,j in enumerate(J): I.paste(j,((i%sp)*px,(i//sp)*px))
    I.save(f'{S0}/outh/{out}.png')
