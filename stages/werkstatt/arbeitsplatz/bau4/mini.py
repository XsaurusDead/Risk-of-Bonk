"""Kleiner Zeichner ohne Browser: GLB-Dateien (Eckfarben × Atlas, Leuchten, einfaches Licht, Tonkurve) als Kontaktbogen.  mini.py ziel.png spalten b h Datei[@gier,neig] …"""
import sys, os, numpy as np; sys.path.insert(0,'/tmp/claude-0/s/770833075347/scratchpad/bau4')
from messe import lade, quat
from PIL import Image, ImageDraw
T=np.asarray(Image.open('/home/user/Risk-of-Bonk/stages/4-duenenglanz/Texturen/DG_Farbe.jpg').convert('RGB')).astype(float)/255; T=T**2.2; TH,TB=T.shape[:2]
def aces(c):
    A=np.array([[.59719,.35458,.04823],[.07600,.90834,.01566],[.02840,.13383,.83777]]); B=np.array([[1.60475,-.53108,-.07367],[-.10208,1.10813,-.00605],[-.00327,-.07276,1.07602]]); c=c@A.T*1.05/.6; c=(c*(c+.0245786)-.000090537)/(c*(.983729*c+.4329510)+.238081); return np.clip(c@B.T,0,1)**(1/2.2)
def teile(p):
    j,acc=lade(p); o=[]
    def geh(i,M):
        q=j['nodes'][i]; L=np.eye(4); L[:3,:3]=quat(q.get('rotation',[0,0,0,1]))*np.array(q.get('scale',[1,1,1]),float); L[:3,3]=q.get('translation',[0,0,0]); M=M@L
        if 'mesh' in q:
            for pr in j['meshes'][q['mesh']]['primitives']:
                a=pr['attributes']; P=acc(a['POSITION'])@M[:3,:3].T+M[:3,3]; N=acc(a['NORMAL'])@M[:3,:3].T; I=acc(pr['indices']).astype(int).reshape(-1,3); m=j['materials'][pr['material']]; pb=m.get('pbrMetallicRoughness',{}); C=acc(a['COLOR_0'])[:,:3] if 'COLOR_0' in a else np.ones((len(P),3))
                if m.get('alphaMode')=='BLEND': continue
                o.append((P,N,acc(a['TEXCOORD_0']) if 'TEXCOORD_0' in a and 'baseColorTexture' in pb else None,C*np.array(pb.get('baseColorFactor',[1,1,1,1])[:3]),I,np.array(m.get('emissiveFactor',[0,0,0]),float)))
        for c in q.get('children',[]): geh(c,M)
    for i in j['scenes'][0]['nodes']: geh(i,np.eye(4))
    return o
def bild(p,b,h,gier=30,neig=14,nah=1.0,s=2):
    O=teile(p); b*=s; h*=s; g,n=np.radians([gier,neig]); f=np.array([np.sin(g)*np.cos(n),np.sin(n),np.cos(g)*np.cos(n)]); r=np.cross([0,1,0],f); r/=np.linalg.norm(r); u=np.cross(f,r); A=np.vstack([x[0] for x in O]); X=A@np.stack([r,u],1); lo,hi=X.min(0),X.max(0); k=min(b/(hi[0]-lo[0]),h/(hi[1]-lo[1]))*.92*nah; m=(lo+hi)/2; Z=np.full((h,b),-1e9); F=np.ones((h,b,3))*np.array([.36,.55,.75]); li=np.array([.45,.75,.5]); li/=np.linalg.norm(li); t=0
    for P,N,U,C,I,E in O:
        S=np.stack([(P@r-m[0])*k+b/2,h/2-(P@u-m[1])*k,P@f],1); t+=len(I)
        for q in I:
            a=S[q]; x0,y0=np.maximum(np.floor(a[:,:2].min(0)).astype(int),0); x1,y1=np.ceil(a[:,:2].max(0)).astype(int)+1; x1=min(x1,b); y1=min(y1,h)
            if x0>=x1 or y0>=y1: continue
            d=(a[1,1]-a[2,1])*(a[0,0]-a[2,0])+(a[2,0]-a[1,0])*(a[0,1]-a[2,1])
            if abs(d)<1e-9: continue
            yy,xx=np.mgrid[y0:y1,x0:x1]+.5; w0=((a[1,1]-a[2,1])*(xx-a[2,0])+(a[2,0]-a[1,0])*(yy-a[2,1]))/d; w1=((a[2,1]-a[0,1])*(xx-a[2,0])+(a[0,0]-a[2,0])*(yy-a[2,1]))/d; w2=1-w0-w1; z=w0*a[0,2]+w1*a[1,2]+w2*a[2,2]; i=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)&(z>Z[y0:y1,x0:x1])
            if not i.any(): continue
            W=np.stack([w0[i],w1[i],w2[i]],1); no=W@N[q]; no/=np.maximum(np.linalg.norm(no,axis=1,keepdims=True),1e-9); no=np.where(no@f[:,None]<0,-no,no); c=W@C[q]
            if U is not None: uv=W@U[q]; c=c*T[np.clip((uv[:,1]*TH).astype(int),0,TH-1),(uv[:,0]*TB).astype(int)%TB]
            Z[y0:y1,x0:x1][i]=z[i]; F[y0:y1,x0:x1][i]=c*(.30+.18*no[:,1:2]+.85*np.clip(no@li,0,1)[:,None])+E
    return Image.fromarray((aces(F)*255).astype(np.uint8)).resize((b//s,h//s),Image.LANCZOS),t
if __name__=='__main__':
    import multiprocessing as mp
    z,sp,b,h=sys.argv[1],*map(int,sys.argv[2:5]); J=[]
    for a in sys.argv[5:]:
        n,_,w=a.partition('@'); w=[float(x) for x in w.split(',')] if w else []; J.append((n if '/' in n else f'/tmp/claude-0/s/770833075347/scratchpad/bau4/stufen/DG_{n}.glb',b,h,*w))
    with mp.Pool(2) as p: R=p.starmap(bild,J)
    B=Image.new('RGB',(b*sp,(h+16)*-(-len(J)//sp)),'#e8e2d6'); D=ImageDraw.Draw(B)
    for i,((I,t),q) in enumerate(zip(R,J)): x,y=i%sp*b,i//sp*(h+16); B.paste(I,(x,y)); D.text((x+3,y+h+2),f'{os.path.basename(q[0])[3:-4]} {t}',fill='#222')
    B.save(z)
